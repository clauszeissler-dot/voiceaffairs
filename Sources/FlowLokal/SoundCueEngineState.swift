import Foundation

/// A-026: Zustand der Klang-Engine, getrennt von AVFoundation und daher testbar.
///
/// Nach einem Gerätewechsel (Headset, Aggregat beim Mitschnitt) darf die Engine
/// nicht im alten Zustand weiterlaufen: Sie bekam am 27.11.2026 vom Gerät 882
/// Frames pro Zyklus bei erlaubten 512, jeder Zyklus scheiterte, der Ton kam nie an
/// und der Abspiel-Rückruf, der sie pausiert, blieb aus. Deshalb zwei Sicherungen:
/// Vor dem nächsten Ton wird neu verbunden, und die Pause kommt notfalls per Zeitlimit.
struct SoundCueEngineState {
    private(set) var needsReconnect = false

    mutating func configurationChanged() { needsReconnect = true }

    /// Liefert genau einmal pro Wechsel `true`: dann Engine stoppen und neu verbinden.
    mutating func takeReconnect() -> Bool {
        defer { needsReconnect = false }
        return needsReconnect
    }

    /// Spätestens dann wird pausiert, auch wenn der Abspiel-Rückruf ausbleibt.
    static func pauseDeadline(cueDuration: TimeInterval) -> TimeInterval {
        guard cueDuration.isFinite, cueDuration > 0 else { return 1.0 }
        return cueDuration + 1.0
    }
}
