import XCTest

/// A-029: Mitschnitte und Dateien bleiben in der Originalsprache. Die feste
/// Diktier-Sprache („de“) übersetzte englische Passagen ins Deutsche.
final class FileLanguageTests: XCTestCase {

    func testStandardIstOriginalspracheJeFenster() {
        XCTAssertNil(FileLanguagePolicy.language(setting: nil, dictation: "de"))
        XCTAssertNil(FileLanguagePolicy.language(setting: "auto", dictation: "de"))
    }

    func testWieDiktatUebernimmtDieDiktierSprache() {
        XCTAssertEqual(FileLanguagePolicy.language(setting: "dictation", dictation: "de"), "de")
        XCTAssertNil(FileLanguagePolicy.language(setting: "dictation", dictation: "auto"))
    }

    func testFesteSpracheBleibtFest() {
        XCTAssertEqual(FileLanguagePolicy.language(setting: "en", dictation: "de"), "en")
    }
}
