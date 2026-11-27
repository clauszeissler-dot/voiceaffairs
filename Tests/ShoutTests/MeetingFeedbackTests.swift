import XCTest

/// A-024: Notetaker über Pille oder Kurzbefehl ohne schwebende Karte, die Pille zeigt
/// die Aufnahme. Erkannte Meetings behalten die Karte, dort ist sie die einzige Anzeige.
/// A-025: Nach dem Stopp ist sichtbar, dass transkribiert bzw. zusammengefasst wird.
@MainActor
final class MeetingFeedbackTests: XCTestCase {

    // MARK: A-024

    func testNotetakerZeigtKeineKarten() {
        XCTAssertFalse(MeetingFeedback.showsRecordingCard(for: .notetaker))
        XCTAssertFalse(MeetingFeedback.showsDoneCard(for: .notetaker))
    }

    func testErkanntesMeetingBehaeltDieKarten() {
        XCTAssertTrue(MeetingFeedback.showsRecordingCard(for: .detectedMeeting))
        XCTAssertTrue(MeetingFeedback.showsDoneCard(for: .detectedMeeting))
    }

    // MARK: A-025

    func testNichtsLaeuftNichtsAnzeigen() {
        XCTAssertNil(MeetingProcessingStatus.current([]))
        XCTAssertNil(MeetingProcessingStatus.current([nil, nil]))
    }

    func testLaufenderAuftragGehtVorWartendem() {
        XCTAssertEqual(MeetingProcessingStatus.current([.waiting, .formatting(progress: 0.3)]),
                       .formatting(progress: 0.3))
        XCTAssertEqual(MeetingProcessingStatus.current([nil, .waiting]), .waiting)
    }

    func testTexteFuerSeitenleisteUndPille() {
        XCTAssertEqual(MeetingProcessingStatus.transcribing(progress: 0.42).title, "Wird transkribiert · 42 %")
        XCTAssertEqual(MeetingProcessingStatus.transcribing(progress: 0).title, "Wird transkribiert")
        XCTAssertEqual(MeetingProcessingStatus.formatting(progress: 0).title, "Wird zusammengefasst")
        XCTAssertEqual(MeetingProcessingStatus.separatingSpeakers.title, "Sprecher werden getrennt")
        XCTAssertEqual(MeetingProcessingStatus.waiting.title, "Wartet auf Transkription")
    }

    func testFortschrittWirdBegrenzt() {
        XCTAssertEqual(MeetingProcessingStatus.formatting(progress: 1.7).title, "Wird zusammengefasst · 100 %")
        XCTAssertEqual(MeetingProcessingStatus.transcribing(progress: .nan).title, "Wird transkribiert")
    }
}
