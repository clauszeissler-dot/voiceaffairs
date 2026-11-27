import Foundation

/// A-030: Prüfmodus. `VoiceAffAIrs --qs-lauf <ausgabeordner> <datei> …`
///
/// Schickt vorhandene Aufnahmen durch denselben Ablauf wie die App (Erkennung,
/// Sprechertrennung, Zusammenfassung) und legt die Ergebnisse samt Zeiten je Stufe
/// in den Ausgabeordner. Nie in den Mitschnitt-Ordner: Dort liegen die gesicherten
/// Transkripte, gegen die der Lauf verglichen wird.
struct QSRunArguments {
    let output: URL
    let files: [URL]

    static let flag = "--qs-lauf"

    static func parse(recordings: URL, _ arguments: [String]) -> QSRunArguments? {
        guard let index = arguments.firstIndex(of: flag), arguments.count > index + 2 else { return nil }
        let output = URL(fileURLWithPath: arguments[index + 1]).standardizedFileURL
        guard output.path != recordings.standardizedFileURL.path else { return nil }
        // Dahinter folgende `-schlüssel wert` sind Einstellungen für diesen Lauf
        // (Argument-Domäne von macOS, nicht gespeichert), keine Dateien.
        let files = arguments[(index + 2)...].prefix { !$0.hasPrefix("-") }
            .map { URL(fileURLWithPath: $0).standardizedFileURL }
        guard !files.isEmpty else { return nil }
        return QSRunArguments(output: output, files: files)
    }
}
