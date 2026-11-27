import XCTest

/// A-030: Zeitprotokoll je Stufe und Prüfmodus für wiederholbare QS-Läufe.
@MainActor
final class QSRunTests: XCTestCase {

    // MARK: Zeitprotokoll

    func testEchtzeitfaktorIstRechenzeitDurchTondauer() {
        let t = PipelineTimings(audio: 600, recognition: 120, speakers: 30, summary: 90, total: 240)
        XCTAssertEqual(t.realtimeFactor, 0.4, accuracy: 0.0001)
    }

    func testEchtzeitfaktorOhneTonIstNull() {
        XCTAssertEqual(PipelineTimings(audio: 0, recognition: 1, speakers: nil, summary: nil, total: 1).realtimeFactor, 0)
    }

    func testAlteAblageOhneZeitenBleibtLesbar() throws {
        let old = #"{"rawText":"a","formattedText":"","segments":[],"duration":1}"#
        let stored = try JSONDecoder().decode(StoredTranscript.self, from: Data(old.utf8))
        XCTAssertNil(stored.timings)
    }

    func testZeitenWerdenMitGespeichert() throws {
        let t = PipelineTimings(audio: 60, recognition: 10, speakers: nil, summary: 5, total: 16)
        let stored = StoredTranscript(rawText: "a", formattedText: "", segments: [], duration: 60,
                                      speakerNote: nil, timings: t)
        let back = try JSONDecoder().decode(StoredTranscript.self, from: JSONEncoder().encode(stored))
        XCTAssertEqual(back.timings, t)
    }

    // MARK: Prüfmodus-Aufruf

    private let rec = URL(fileURLWithPath: "/Users/test/Library/Application Support/shout/Recordings")

    func testPruefmodusErkenntAusgabeordnerUndDateien() {
        let run = QSRunArguments.parse(recordings: rec, ["app", "--qs-lauf", "/tmp/aus", "/a/x.m4a", "/a/y.m4a"])
        XCTAssertEqual(run?.output.path, "/tmp/aus")
        XCTAssertEqual(run?.files.map(\.path), ["/a/x.m4a", "/a/y.m4a"])
    }

    func testOhneSchalterKeinPruefmodus() {
        XCTAssertNil(QSRunArguments.parse(recordings: rec, ["app"]))
        XCTAssertNil(QSRunArguments.parse(recordings: rec, ["app", "-NSDocumentRevisionsDebugMode", "YES"]))
    }

    func testOhneDateienKeinPruefmodus() {
        XCTAssertNil(QSRunArguments.parse(recordings: rec, ["app", "--qs-lauf", "/tmp/aus"]))
    }

    /// Der Prüfmodus darf nie in den Mitschnitt-Ordner schreiben: Dort liegen die
    /// gesicherten Transkripte, die der Lauf als Vergleich braucht.
    func testAusgabeImMitschnittOrdnerWirdAbgelehnt() {
        XCTAssertNil(QSRunArguments.parse(recordings: rec, ["app", "--qs-lauf", rec.path, "/a/x.m4a"]))
        XCTAssertNil(QSRunArguments.parse(recordings: rec, ["app", "--qs-lauf", rec.path + "/", "/a/x.m4a"]))
    }

    /// Einstellungen für einen Lauf kommen als `-schlüssel wert` dahinter (Argument-
    /// Domäne, nicht gespeichert) und dürfen nicht als Datei gelten.
    func testEinstellungenNachDenDateienSindKeineDateien() {
        let run = QSRunArguments.parse(recordings: rec, ["app", "--qs-lauf", "/tmp/aus", "/a/x.m4a",
                                                         "-fileTranscriptionLanguage", "de"])
        XCTAssertEqual(run?.files.map(\.path), ["/a/x.m4a"])
    }
}
