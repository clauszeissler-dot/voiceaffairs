import XCTest

/// A-029 (Nachtrag): Transkript in Originalsprache, Protokoll und Zusammenfassung
/// immer auf Deutsch – auch wenn ein Abschnitt englisch ist (Claus 27.11.2026).
final class MinutesLanguageTests: XCTestCase {

    func testAbschnittsPromptVerlangtDeutsch() {
        let prompt = Formatter.minutesSectionPrompt(termHint: nil)
        XCTAssertTrue(prompt.contains("Antworte immer auf Deutsch"))
        XCTAssertFalse(prompt.contains("derselben Sprache"))
    }

    func testZusammenfassungsPromptVerlangtDeutsch() {
        let prompt = Formatter.minutesSummaryPrompt
        XCTAssertTrue(prompt.contains("Antworte immer auf Deutsch"))
        XCTAssertFalse(prompt.contains("derselben Sprache"))
    }

    func testFachbegriffeBleibenImAbschnittsPrompt() {
        XCTAssertTrue(Formatter.minutesSectionPrompt(termHint: "VoiceAffAIrs").contains("VoiceAffAIrs"))
    }
}
