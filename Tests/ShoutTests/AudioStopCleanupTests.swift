import XCTest

/// A-026: Nach dem Stopp eines Mitschnitts lief die Engine der Klang-Signale vier
/// Minuten in einer Fehlerschleife (TooManyFramesToProcess 882 > 512) und hielt das
/// Headset belegt; der Stopp-Ton war nicht zu hören.
/// Ursache 1: Das Aufräumen fasste bei „Beides“/„Systemton“ den nie benutzten
/// Mikrofon-Eingang der Engine an und löste so einen Gerätewechsel aus.
/// Ursache 2: Die Klang-Engine startete danach im veralteten Zustand und wurde
/// nur über den Abspiel-Rückruf pausiert, der in der Fehlerschleife nie kam.
@MainActor
final class AudioStopCleanupTests: XCTestCase {

    // MARK: Ursache 1 – Mikrofon-Eingang nur freigeben, wenn er benutzt wurde

    func testSystemtonUndBeidesFassenDenEngineEingangNichtAn() {
        XCTAssertFalse(MeetingRecorder.releasesEngineInput(for: .both))
        XCTAssertFalse(MeetingRecorder.releasesEngineInput(for: .systemAudio))
    }

    func testMikrofonAufnahmeGibtDenEngineEingangFrei() {
        XCTAssertTrue(MeetingRecorder.releasesEngineInput(for: .microphone))
    }

    // MARK: Ursache 2 – Klang-Engine nach Gerätewechsel neu verbinden

    func testNachGeraetewechselWirdVorDemNaechstenTonNeuVerbunden() {
        var state = SoundCueEngineState()
        state.configurationChanged()
        XCTAssertTrue(state.takeReconnect())
    }

    func testOhneGeraetewechselKeinNeuverbinden() {
        var state = SoundCueEngineState()
        XCTAssertFalse(state.takeReconnect())
    }

    func testNeuverbindenNurEinmalProWechsel() {
        var state = SoundCueEngineState()
        state.configurationChanged()
        XCTAssertTrue(state.takeReconnect())
        XCTAssertFalse(state.takeReconnect())
    }

    // MARK: Ursache 2 – Pause per Zeitlimit, auch wenn der Rückruf nie kommt

    func testZeitlimitIstTonlaengePlusEineSekunde() {
        XCTAssertEqual(SoundCueEngineState.pauseDeadline(cueDuration: 0.6), 1.6, accuracy: 0.0001)
    }

    func testZeitlimitBeiUngueltigerTonlaenge() {
        XCTAssertEqual(SoundCueEngineState.pauseDeadline(cueDuration: -3), 1.0, accuracy: 0.0001)
        XCTAssertEqual(SoundCueEngineState.pauseDeadline(cueDuration: .nan), 1.0, accuracy: 0.0001)
    }
}
