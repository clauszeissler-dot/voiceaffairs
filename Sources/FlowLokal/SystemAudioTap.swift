#if os(macOS)
import AVFoundation
import CoreAudio
import os
import Foundation

/// Rechnet die Tap-Samples ins Dateiformat um und baut den Converter neu, sobald
/// sich die Eingangsrate ändert — sonst stimmt die Länge des Mitschnitts nicht.
final class TapResampler {
    let outputFormat: AVAudioFormat
    private var inputFormat: AVAudioFormat?
    private var converter: AVAudioConverter?

    init(outputFormat: AVAudioFormat) { self.outputFormat = outputFormat }

    func convert(_ samples: [Float], rate: Double) -> AVAudioPCMBuffer? {
        guard rate > 0, !samples.isEmpty else { return nil }
        if inputFormat?.sampleRate != rate {
            guard let format = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: rate,
                                             channels: 1, interleaved: false),
                  let next = AVAudioConverter(from: format, to: outputFormat) else { return nil }
            inputFormat = format
            converter = next
        }
        guard let inputFormat, let converter,
              let source = AVAudioPCMBuffer(pcmFormat: inputFormat,
                                            frameCapacity: AVAudioFrameCount(samples.count)),
              let channel = source.floatChannelData?[0] else { return nil }
        samples.withUnsafeBufferPointer { channel.update(from: $0.baseAddress!, count: samples.count) }
        source.frameLength = AVAudioFrameCount(samples.count)

        let capacity = AVAudioFrameCount(Double(samples.count) * outputFormat.sampleRate / rate) + 1_024
        guard let converted = AVAudioPCMBuffer(pcmFormat: outputFormat, frameCapacity: capacity) else { return nil }
        var delivered = false
        var error: NSError?
        converter.convert(to: converted, error: &error) { _, status in
            if delivered { status.pointee = .noDataNow; return nil }
            delivered = true
            status.pointee = .haveData
            return source
        }
        guard error == nil, converted.frameLength > 0 else { return nil }
        return converted
    }
}

/// Greift den **Systemton** ab — den Ton, den andere Programme ausgeben (Zoom,
/// Teams, Meet). Ab macOS 14.2 über einen Core-Audio-Process-Tap.
///
/// Drei Dinge daran sind nicht offensichtlich und haben je einen Nachmittag
/// gekostet:
///
/// 1. **Das abgegriffene Ausgabegerät MUSS als Haupt-Sub-Gerät ins Aggregat.**
///    Ohne Sub-Gerät hat das Aggregat keine Taktquelle: Es läuft, ruft brav den
///    IOProc auf und liefert ausschließlich Nullen.
/// 2. **Ohne `NSAudioCaptureUsageDescription` in der Info.plist** kann die App die
///    nötige Berechtigung gar nicht erst anfragen. Auch dann kommen Nullen statt
///    eines Fehlers — es gibt keinen Rückgabewert, an dem man das erkennt.
/// 3. **Die Eingänge des Ausgabegeräts landen mit im Puffer.** Ein Audio-Interface
///    bringt seine eigenen Eingänge mit (bei einem Apollo 32 Stück); wer alle
///    Puffer zusammenmischt, nimmt sie ungefragt auf. Der Tap ist immer der
///    LETZTE Puffer, weil die Tap-Liste hinter der Sub-Geräte-Liste steht.
@available(macOS 14.2, *)
final class SystemAudioTap {

    /// Mono-Samples, die Rate, in der sie gerade kommen, und der Spitzenpegel des
    /// Mikrofons allein (`nil` ohne Mikrofon). Wird auf dem Audio-Thread gerufen.
    /// Samples, Rate, Mikrofon-Spitze, Systemton-Spitze (A-027).
    private var onSamples: (([Float], Double, Float?, Float) -> Void)?

    /// UID des Mikrofons, das tatsächlich im Aggregat steckt — für den Hinweis,
    /// wenn von dort nichts kommt.
    private(set) var microphoneUID: String?

    private var tap = AudioObjectID(kAudioObjectUnknown)
    private var aggregate = AudioObjectID(kAudioObjectUnknown)
    private var procID: AudioDeviceIOProcID?

    /// Abtastrate des Aggregats — sie richtet sich nach dem Ausgabegerät und kann
    /// während der Aufnahme wechseln (Bluetooth-Headset: 48 kHz Musik, 16 kHz Gespräch).
    var sampleRate: Double { rate.withLock { $0 } }
    private let rate = OSAllocatedUnfairLock(initialState: 48_000.0)
    private var rateListener: AudioObjectPropertyListenerBlock?
    private static let rateQueue = DispatchQueue(label: "shout.meeting.rate")
    /// Sollen die Eingänge der Sub-Geräte (Mikrofon) mit aufgenommen werden?
    private var includeSubDevices = false

    // MARK: - Steuerung

    /// - Parameter includeMicrophone: Nimmt zusätzlich das Mikrofon auf. Es kommt
    ///   als Sub-Gerät ins SELBE Aggregat — nur so teilen sich beide Quellen einen
    ///   Takt. Zwei getrennt laufende Geräte würden über eine Stunde auseinander
    ///   driften.
    /// - Parameter microphoneUID: Das Mikrofon aus den Einstellungen. `nil` nimmt
    ///   den Standard-Eingang von macOS.
    /// - Parameter onlyProcesses: Prozessobjekte, die allein abgegriffen werden
    ///   sollen. Leer = alles außer dem eigenen Ton. Die Meeting-Erkennung kennt
    ///   den Prozess und reicht ihn durch: Sonst läge die Musik, die nebenher
    ///   lief, mit im Mitschnitt — bei einem Mitschnitt, den man nicht selbst
    ///   gestartet hat, ist das nicht zumutbar.
    func start(includeMicrophone: Bool,
               microphoneUID: String? = nil,
               onlyProcesses: [AudioObjectID] = [],
               onSamples: @escaping ([Float], Double, Float?, Float) -> Void) throws {
        self.onSamples = onSamples
        self.includeSubDevices = includeMicrophone

        let output = try Self.defaultDevice(selector: kAudioHardwarePropertyDefaultOutputDevice)
        let outputUID = try Self.stringProperty(output, kAudioDevicePropertyDeviceUID)

        let description: CATapDescription
        if onlyProcesses.isEmpty {
            // Eigene Klang-Signale ausschließen — sonst steht der Start-Ton im Mitschnitt.
            let excluded: [AudioObjectID] = Self.ownProcessObject().map { [$0] } ?? []
            description = CATapDescription(monoGlobalTapButExcludeProcesses: excluded)
        } else {
            description = CATapDescription(monoMixdownOfProcesses: onlyProcesses)
        }
        description.name = "VoiceAffAIrs"
        description.isPrivate = true
        description.muteBehavior = CATapMuteBehavior.unmuted   // Das Meeting soll hörbar bleiben.
        try Self.check(AudioHardwareCreateProcessTap(description, &tap), "Tap anlegen")
        let tapUID = try Self.stringProperty(tap, kAudioTapPropertyUID)

        var subDevices: [[String: Any]] = [[kAudioSubDeviceUIDKey: outputUID]]
        if includeMicrophone {
            let inputUID = try microphoneUID ?? Self.stringProperty(
                Self.defaultDevice(selector: kAudioHardwarePropertyDefaultInputDevice),
                kAudioDevicePropertyDeviceUID)
            self.microphoneUID = inputUID
            // Nur hinzufügen, wenn es nicht ohnehin dasselbe Gerät ist (ein
            // Interface bedient oft Ein- und Ausgang).
            if inputUID != outputUID {
                subDevices.append([kAudioSubDeviceUIDKey: inputUID,
                                   kAudioSubDeviceDriftCompensationKey: true])
            }
        }

        let settings: [String: Any] = [
            kAudioAggregateDeviceNameKey: "VoiceAffAIrs Mitschnitt",
            kAudioAggregateDeviceUIDKey: UUID().uuidString,
            // Privat: Das Gerät taucht in keiner Geräteliste des Systems auf.
            kAudioAggregateDeviceIsPrivateKey: true,
            kAudioAggregateDeviceIsStackedKey: false,
            // A-016: Mit Autostart wartet das Aggregat auf den ersten Ton und liefert in
            // der Stille nichts — Pausen fehlten dann in der Länge des Mitschnitts.
            kAudioAggregateDeviceTapAutoStartKey: false,
            kAudioAggregateDeviceMainSubDeviceKey: outputUID,
            kAudioAggregateDeviceSubDeviceListKey: subDevices,
            kAudioAggregateDeviceTapListKey: [[kAudioSubTapUIDKey: tapUID,
                                               kAudioSubTapDriftCompensationKey: true]],
        ]
        try Self.check(AudioHardwareCreateAggregateDevice(settings as CFDictionary, &aggregate),
                       "Aggregat anlegen")

        var address = AudioObjectPropertyAddress(mSelector: kAudioDevicePropertyStreamFormat,
                                                 mScope: kAudioObjectPropertyScopeInput,
                                                 mElement: kAudioObjectPropertyElementMain)
        var asbd = AudioStreamBasicDescription()
        var size = UInt32(MemoryLayout<AudioStreamBasicDescription>.size)
        try Self.check(AudioObjectGetPropertyData(aggregate, &address, 0, nil, &size, &asbd),
                       "Format lesen")
        // Nicht dem Stream-Format glauben: Es meldet die Rate des Taps (48 kHz),
        // geliefert wird im Takt des Aggregats.
        let streamRate = asbd.mSampleRate
        refreshRate(streamRate: streamRate)
        let listener: AudioObjectPropertyListenerBlock = { [weak self] _, _ in
            self?.refreshRate(streamRate: streamRate)
        }
        var rateAddress = Self.nominalRateAddress
        try Self.check(AudioObjectAddPropertyListenerBlock(aggregate, &rateAddress, Self.rateQueue, listener),
                       "Rate überwachen")
        rateListener = listener

        try Self.check(AudioDeviceCreateIOProcIDWithBlock(&procID, aggregate, nil) {
            [weak self] _, input, _, _, _ in
            self?.handle(input)
        }, "IOProc anlegen")
        try Self.check(AudioDeviceStart(aggregate, procID), "Aufnahme starten")
        refreshRate(streamRate: streamRate)
    }

    /// Die Rate, in der die Samples wirklich kommen: die nominale Rate des Aggregats.
    nonisolated static func effectiveRate(nominal: Double, stream: Double) -> Double {
        if nominal > 0 { return nominal }
        return stream > 0 ? stream : 48_000
    }

    private static var nominalRateAddress: AudioObjectPropertyAddress {
        AudioObjectPropertyAddress(mSelector: kAudioDevicePropertyNominalSampleRate,
                                   mScope: kAudioObjectPropertyScopeGlobal,
                                   mElement: kAudioObjectPropertyElementMain)
    }

    private func refreshRate(streamRate: Double) {
        var address = Self.nominalRateAddress
        var nominal = 0.0
        var size = UInt32(MemoryLayout<Double>.size)
        if AudioObjectGetPropertyData(aggregate, &address, 0, nil, &size, &nominal) != noErr { nominal = 0 }
        let value = Self.effectiveRate(nominal: nominal, stream: streamRate)
        rate.withLock { $0 = value }
    }

    func stop() {
        if aggregate != AudioObjectID(kAudioObjectUnknown) {
            if let rateListener {
                var address = Self.nominalRateAddress
                AudioObjectRemovePropertyListenerBlock(aggregate, &address, Self.rateQueue, rateListener)
            }
            rateListener = nil
            AudioDeviceStop(aggregate, procID)
            if let procID { AudioDeviceDestroyIOProcID(aggregate, procID) }
            AudioHardwareDestroyAggregateDevice(aggregate)
        }
        if tap != AudioObjectID(kAudioObjectUnknown) { AudioHardwareDestroyProcessTap(tap) }
        procID = nil
        aggregate = AudioObjectID(kAudioObjectUnknown)
        tap = AudioObjectID(kAudioObjectUnknown)
        onSamples = nil
    }

    deinit { stop() }

    // MARK: - Audio-Thread

    private func handle(_ input: UnsafePointer<AudioBufferList>) {
        let list = UnsafeMutableAudioBufferListPointer(UnsafeMutablePointer(mutating: input))
        guard let callback = onSamples else { return }
        let result = Self.mix(list, includeSubDevices: includeSubDevices)
        guard !result.samples.isEmpty else { return }
        callback(result.samples, sampleRate, result.microphonePeak, result.systemPeak)
    }

    /// Mischt die Puffer zu Mono und misst nebenbei das Mikrofon für sich.
    /// Getrennt gemessen, weil der Ton der anderen sonst ein stummes Mikrofon
    /// verdeckt: Die Mischung schlägt aus, die eigene Stimme fehlt trotzdem.
    /// `microphonePeak` ist `nil` bei „nur Systemton" und 0, wenn vor dem Tap gar
    /// kein Puffer liegt — dann steckt kein Mikrofon im Aggregat.
    static func mix(_ list: UnsafeMutableAudioBufferListPointer,
                    includeSubDevices: Bool) -> (samples: [Float], microphonePeak: Float?, systemPeak: Float) {
        guard list.count > 0 else { return ([], nil, 0) }

        // Der Tap ist der letzte Puffer. Bei „nur Systemton" ist er der einzige, der
        // uns interessiert: Die davor sind die Eingänge des Ausgabegeräts, und die
        // ungefragt aufzunehmen wäre ein Fehler mit Ansage.
        let tapIndex = list.count - 1
        let first = includeSubDevices ? 0 : tapIndex

        var mixed: [Float] = []
        var microphonePeak: Float = 0
        // A-027: Systemton für sich, damit die App zeigt, was vom Meeting ankommt.
        var systemPeak: Float = 0
        for index in first...tapIndex {
            let buffer = list[index]
            guard let data = buffer.mData else { continue }
            let channels = max(1, Int(buffer.mNumberChannels))
            let total = Int(buffer.mDataByteSize) / MemoryLayout<Float>.size
            let frames = total / channels
            guard frames > 0 else { continue }
            let samples = data.assumingMemoryBound(to: Float.self)

            if index < tapIndex {
                for i in 0..<frames * channels { microphonePeak = max(microphonePeak, abs(samples[i])) }
            } else {
                for i in 0..<frames * channels { systemPeak = max(systemPeak, abs(samples[i])) }
            }
            if mixed.isEmpty { mixed = Array(repeating: 0, count: frames) }
            let usable = min(frames, mixed.count)
            for frame in 0..<usable {
                var sum: Float = 0
                for channel in 0..<channels { sum += samples[frame * channels + channel] }
                mixed[frame] += sum / Float(channels)
            }
        }
        guard !mixed.isEmpty else { return ([], nil, 0) }

        // Bei zwei Quellen halbieren, damit die Summe nicht übersteuert.
        let sources = includeSubDevices ? Float(max(1, tapIndex - first + 1)) : 1
        if sources > 1 { for i in mixed.indices { mixed[i] /= sources } }
        return (mixed, includeSubDevices ? microphonePeak : nil, systemPeak)
    }

    // MARK: - Core-Audio-Kleinkram

    private static func check(_ status: OSStatus, _ what: String) throws {
        guard status != noErr else { return }
        throw MeetingRecorderError.systemAudioFailed("\(what) (\(status))")
    }

    private static func defaultDevice(selector: AudioObjectPropertySelector) throws -> AudioObjectID {
        var address = AudioObjectPropertyAddress(mSelector: selector,
                                                 mScope: kAudioObjectPropertyScopeGlobal,
                                                 mElement: kAudioObjectPropertyElementMain)
        var device = AudioObjectID(kAudioObjectUnknown)
        var size = UInt32(MemoryLayout<AudioObjectID>.size)
        try check(AudioObjectGetPropertyData(AudioObjectID(kAudioObjectSystemObject), &address,
                                             0, nil, &size, &device), "Standardgerät lesen")
        return device
    }

    private static func stringProperty(_ object: AudioObjectID,
                                       _ selector: AudioObjectPropertySelector) throws -> String {
        var address = AudioObjectPropertyAddress(mSelector: selector,
                                                 mScope: kAudioObjectPropertyScopeGlobal,
                                                 mElement: kAudioObjectPropertyElementMain)
        var value: CFString = "" as CFString
        var size = UInt32(MemoryLayout<CFString>.size)
        try check(AudioObjectGetPropertyData(object, &address, 0, nil, &size, &value), "UID lesen")
        return value as String
    }

    /// AudioObjectID des eigenen Prozesses, um ihn vom Tap auszunehmen.
    private static func ownProcessObject() -> AudioObjectID? {
        var pid = getpid()
        var address = AudioObjectPropertyAddress(
            mSelector: kAudioHardwarePropertyTranslatePIDToProcessObject,
            mScope: kAudioObjectPropertyScopeGlobal,
            mElement: kAudioObjectPropertyElementMain)
        var object = AudioObjectID(kAudioObjectUnknown)
        var size = UInt32(MemoryLayout<AudioObjectID>.size)
        let status = AudioObjectGetPropertyData(AudioObjectID(kAudioObjectSystemObject), &address,
                                                UInt32(MemoryLayout<pid_t>.size), &pid, &size, &object)
        return status == noErr ? object : nil
    }
}
#endif
