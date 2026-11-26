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
