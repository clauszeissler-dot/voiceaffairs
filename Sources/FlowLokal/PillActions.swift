import Foundation

/// Gemeinsame Auswahl für Maus und globale Tasten; erzeugt selbst keine Aufnahme.
enum PillAction: CaseIterable {
    case dictation, notetaker, scratchpad

    func perform(dictation: () -> Void, notetaker: () -> Void, scratchpad: () -> Void) {
        switch self {
        case .dictation: dictation()
        case .notetaker: notetaker()
        case .scratchpad: scratchpad()
        }
    }

    func title(isMeetingRecording: Bool) -> String {
        switch self {
        case .dictation: return "Diktieren"
        case .notetaker: return isMeetingRecording ? "Notetaker stoppen" : "Notetaker starten"
        case .scratchpad: return "Scratchpad"
        }
    }
}

enum PillPreferences {
    static func isEnabled(in defaults: UserDefaults) -> Bool { defaults.object(forKey: "persistentPill") as? Bool ?? true }
    static func anchor(in defaults: UserDefaults) -> String { defaults.string(forKey: "pillAnchor") ?? "rightCenter" }
}

/// A-024: Woher ein Mitschnitt gestartet wurde.
enum MeetingStartOrigin { case notetaker, detectedMeeting }

/// Beim Notetaker zeigt die Pille die Aufnahme (Claus, 27.11.2026: keine Karte).
/// Ein erkanntes Meeting behält die Karte: Dort fragt sie zuerst und ist danach die
/// einzige Anzeige mit Stopp-Knopf.
enum MeetingFeedback {
    static func showsRecordingCard(for origin: MeetingStartOrigin) -> Bool { origin == .detectedMeeting }
    static func showsDoneCard(for origin: MeetingStartOrigin) -> Bool { origin == .detectedMeeting }
}
