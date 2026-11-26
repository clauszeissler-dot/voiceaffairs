import AVFoundation
import XCTest

/// A-016: Der Mitschnitt war nur ein Drittel so lang. Ein Bluetooth-Headset im
/// Gesprächsmodus taktet das Aggregat mit 16 kHz, das Stream-Format meldet 48 kHz.
@available(macOS 14.2, *)
final class SystemAudioRateTests: XCTestCase {

    func testRateDesAggregatsGewinntGegenDasStreamFormat() {
        XCTAssertEqual(SystemAudioTap.effectiveRate(nominal: 16_000, stream: 48_000), 16_000)
        XCTAssertEqual(SystemAudioTap.effectiveRate(nominal: 48_000, stream: 48_000), 48_000)
        XCTAssertEqual(SystemAudioTap.effectiveRate(nominal: 0, stream: 44_100), 44_100)
        XCTAssertEqual(SystemAudioTap.effectiveRate(nominal: 0, stream: 0), 48_000)
    }

    private func seconds(_ resampler: TapResampler, rate: Double, duration: Double) -> Double {
        let chunk = Int(rate / 50)
        var frames = 0
        for _ in 0..<Int(duration * 50) {
            let samples = [Float](repeating: 0.1, count: chunk)
            frames += Int(resampler.convert(samples, rate: rate)?.frameLength ?? 0)
        }
        return Double(frames) / resampler.outputFormat.sampleRate
    }

    private func writeFormat() -> AVAudioFormat {
        AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: 16_000, channels: 1, interleaved: false)!
    }

    func testDauerBleibtBeiJederEingangsrate() {
        for rate in [16_000.0, 24_000, 44_100, 48_000] {
            let resampler = TapResampler(outputFormat: writeFormat())
            XCTAssertEqual(seconds(resampler, rate: rate, duration: 2), 2, accuracy: 0.02, "\(rate)")
        }
    }

    func testRatenwechselWaehrendDerAufnahmeAendertDieDauerNicht() {
        let resampler = TapResampler(outputFormat: writeFormat())
        let total = seconds(resampler, rate: 48_000, duration: 1)
            + seconds(resampler, rate: 16_000, duration: 1)
            + seconds(resampler, rate: 48_000, duration: 1)
        XCTAssertEqual(total, 3, accuracy: 0.03)
    }

    func testUngueltigeRateLiefertNichts() {
        let resampler = TapResampler(outputFormat: writeFormat())
        XCTAssertNil(resampler.convert([0.1, 0.1], rate: 0))
        XCTAssertNil(resampler.convert([], rate: 48_000))
    }
}
