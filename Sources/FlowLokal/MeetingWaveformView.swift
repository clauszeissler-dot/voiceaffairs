import SwiftUI

/// Both meeting indicators render the same level and pause state.
struct MeetingWaveformView: View {
    let level: Float
    let paused: Bool
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 15, paused: paused || reduceMotion)) { timeline in
            HStack(spacing: 3) {
                ForEach(0..<5) { index in
                    Capsule().fill(Color.shoutLive)
                        .frame(width: 3, height: RecordingWaveform.height(
                            index: index, level: level, time: timeline.date.timeIntervalSinceReferenceDate,
                            paused: paused, reduceMotion: reduceMotion))
                }
            }
            .frame(width: 27, height: 24)
        }
        .accessibilityHidden(true)
    }
}

struct MeetingRecordingTile: View {
    @ObservedObject var recorder: MeetingRecorder
    let openMeeting: () -> Void

    var body: some View {
        Button(action: openMeeting) {
            HStack(spacing: 12) {
                MeetingWaveformView(level: recorder.level, paused: recorder.isPaused)
                VStack(alignment: .leading, spacing: 4) {
                    Text(Loc.t(recorder.isPaused ? "Aufnahme pausiert" : "Aufnahme läuft"))
                        .font(.system(size: 12, weight: .semibold))
                    Text(DurationText.clock(recorder.duration))
                        .font(.system(size: 12, design: .monospaced)).monospacedDigit()
                }
                .foregroundStyle(Color.brandText)
                Spacer(minLength: 0)
            }
            .padding(12)
            .background(RoundedRectangle(cornerRadius: 10).fill(Color.shoutPanel))
        }
        .buttonStyle(.plain)
        .help(Loc.t("Meeting öffnen"))
    }
}

/// A-025: Durchlaufende Welle, solange ein Mitschnitt transkribiert oder
/// zusammengefasst wird. Teal statt Aufnahme-Orange: Es wird nicht mehr aufgenommen.
struct MeetingProcessingWave: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        TimelineView(.animation(minimumInterval: 1.0 / 20, paused: reduceMotion)) { timeline in
            let t = timeline.date.timeIntervalSinceReferenceDate
            HStack(spacing: 3) {
                ForEach(0..<5) { i in
                    let wave = reduceMotion ? 0.5 : (sin(t * 4.0 - Double(i) * 0.7) + 1) / 2
                    Capsule().fill(Color.brandTealText)
                        .frame(width: 3, height: 4 + 10 * wave)
                        .opacity(0.4 + 0.6 * wave)
                }
            }
            .frame(width: 27, height: 24)
        }
        .accessibilityHidden(true)
    }
}

/// A-025: Seitenleiste zeigt, dass nach dem Stopp noch gerechnet wird. Fragt den
/// Stand jede Sekunde ab, weil die Aufträge ihren Zustand einzeln veröffentlichen.
struct MeetingProcessingTile: View {
    @ObservedObject var queue: FileTranscriptionQueue
    let openMeeting: () -> Void

    var body: some View {
        TimelineView(.periodic(from: .now, by: 1)) { _ in
            if let status = queue.meetingProcessingStatus {
                Button(action: openMeeting) {
                    HStack(spacing: 12) {
                        MeetingProcessingWave()
                        Text(Loc.t(status.title))
                            .font(.system(size: 12, weight: .semibold))
                            .foregroundStyle(Color.brandText)
                            .fixedSize(horizontal: false, vertical: true)
                        Spacer(minLength: 0)
                    }
                    .padding(12)
                    .background(RoundedRectangle(cornerRadius: 10).fill(Color.shoutPanel))
                }
                .buttonStyle(.plain)
                .help(Loc.t("Meeting öffnen"))
                .padding(10)   // nur mit Inhalt, sonst bliebe ein leerer Rand
            }
        }
    }
}
