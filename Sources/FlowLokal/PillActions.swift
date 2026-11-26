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
