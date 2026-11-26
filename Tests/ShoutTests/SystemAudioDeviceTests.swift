import XCTest

/// A-016, Abnahme am echten Gerät: nur lokal mit TEST_RUNNER_AUDIO_GERAET=<Sekunden>.
/// Ohne Tonerlaubnis kommen Nullen im richtigen Takt — für die Dauer reicht das.
@available(macOS 14.2, *)
@MainActor
final class SystemAudioDeviceTests: XCTestCase {

    func testMitschnittDauerEntsprichtDerUhr() async throws {
        guard let value = ProcessInfo.processInfo.environment["AUDIO_GERAET"], let wanted = Double(value) else {
            throw XCTSkip("Nur lokal am echten Gerät")
        }
        let recorder = MeetingRecorder()
        try recorder.start(source: .systemAudio)
        let begin = Date()
        try await Task.sleep(nanoseconds: UInt64(wanted * 1_000_000_000))
        let recorded = recorder.duration
        let elapsed = Date().timeIntervalSince(begin)
        recorder.cancel()
        print("AUDIO_GERAET aufgenommen=\(String(format: "%.2f", recorded)) uhr=\(String(format: "%.2f", elapsed))")
        XCTAssertEqual(recorded, elapsed, accuracy: elapsed * 0.02 + 0.35)
    }
}
