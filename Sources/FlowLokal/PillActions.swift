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

/// A-035 (Claus 30.11.2026): Die Pille klappt beim Überfahren auf und ohne Klick
/// nach dem Verlassen wieder zu. Reine Zustandslogik; die Uhr stellt der Aufrufer.
/// Jeder neue Auftrag macht ältere ungültig, damit kurzes Zurückkehren die
/// Pille offen hält und ein schnelles Vorbeistreifen sie nicht öffnet.
struct PillHover {
    static let openDelay: TimeInterval = 0.12
    static let closeDelay: TimeInterval = 0.6

    struct Timer: Equatable {
        enum Kind { case open, close }
        let kind: Kind
        let token: Int
        var delay: TimeInterval { kind == .open ? PillHover.openDelay : PillHover.closeDelay }
    }

    private(set) var expanded = false
    private var token = 0

    /// Maus kommt auf die Pille. `canExpand` ist falsch während Diktat und Verarbeitung.
    mutating func entered(canExpand: Bool) -> Timer? {
        token += 1
        guard canExpand, !expanded else { return nil }
        return Timer(kind: .open, token: token)
    }

    /// Maus verlässt die Pille.
    mutating func exited() -> Timer? {
        token += 1
        return expanded ? Timer(kind: .close, token: token) : nil
    }

    /// Ein Auftrag ist abgelaufen. Liefert, ob sich der Zustand geändert hat.
    mutating func fired(_ timer: Timer) -> Bool {
        guard timer.token == token else { return false }
        let target = timer.kind == .open
        guard expanded != target else { return false }
        expanded = target
        return true
    }

    /// Klick auf die Pille bleibt als Weg erhalten.
    mutating func toggle() { token += 1; expanded.toggle() }

    /// Aktion gewählt oder Modus gewechselt: sofort zu.
    mutating func collapse() { token += 1; expanded = false }
}
