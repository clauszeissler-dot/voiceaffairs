import Foundation

/// Shared by the meeting pill and sidebar. No recorder or timer side effects.
enum RecordingWaveform {
    static func height(index: Int, level: Float, time: TimeInterval,
                       paused: Bool = false, reduceMotion: Bool = false) -> Double {
        guard !paused else { return 4 }
        let amplitude = level.isFinite ? Double(min(1, max(0, level))) : 0
        let phase = Double(index) * 0.9
        let motion = reduceMotion ? 0.5 : (sin(time * 2.4 + phase) + 1) / 2
        let weight = 0.65 + 0.35 * (sin(phase) + 1) / 2
        return 4 + 2 * motion + 18 * amplitude * weight
    }
}

/// Filtering never changes the catalog or deletes downloaded files.
enum ModelVisibility {
    static func filter<T>(_ models: [T], showAll: Bool, selected: String,
                          recommended: String?, downloaded: Set<String>, id: (T) -> String) -> [T] {
        models.filter { showAll || id($0) == selected || id($0) == recommended || downloaded.contains(id($0)) }
    }
}

enum RecentDictations {
    struct Group<T> {
        let day: Date
        let entries: [T]
    }

    static func groups<T>(_ entries: [T], calendar: Calendar, limit: Int, date: (T) -> Date) -> [Group<T>] {
        let recent = entries.sorted { date($0) > date($1) }.prefix(max(0, limit))
        let grouped = Dictionary(grouping: recent) { calendar.startOfDay(for: date($0)) }
        return grouped.keys.sorted(by: >).map { Group(day: $0, entries: grouped[$0] ?? []) }
    }
}

enum DurationText {
    static func clock(_ seconds: TimeInterval) -> String {
        guard seconds.isFinite, seconds > 0, seconds < Double(Int.max) else { return "0:00" }
        let total = Int(seconds)
        return total >= 3600
            ? String(format: "%d:%02d:%02d", total / 3600, (total % 3600) / 60, total % 60)
            : String(format: "%d:%02d", total / 60, total % 60)
    }
}

/// A-025: Was Pille und Seitenleiste nach einem Mitschnitt melden.
enum MeetingProcessingStatus: Equatable {
    case waiting
    case transcribing(progress: Double)
    case separatingSpeakers
    case formatting(progress: Double)

    /// Ein laufender Auftrag geht vor einem wartenden.
    static func current(_ states: [MeetingProcessingStatus?]) -> MeetingProcessingStatus? {
        let active = states.compactMap { $0 }
        return active.first { $0 != .waiting } ?? active.first
    }

    var title: String {
        switch self {
        case .waiting: return "Wartet auf Transkription"
        case .separatingSpeakers: return "Sprecher werden getrennt"
        case .transcribing(let p): return Self.withPercent("Wird transkribiert", p)
        case .formatting(let p): return Self.withPercent("Wird zusammengefasst", p)
        }
    }

    private static func withPercent(_ text: String, _ progress: Double) -> String {
        guard progress.isFinite, progress > 0 else { return text }
        return "\(text) · \(Int((min(1, progress) * 100).rounded())) %"
    }
}
