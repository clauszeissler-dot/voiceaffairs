import AppKit
import SwiftUI

/// Read-only start page; statistics stay cumulative even when history is cleared.
struct StartView: View {
    @ObservedObject var stats: StatsStore
    @ObservedObject var history: DictationHistory

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 24) {
                Text(Loc.t("Start")).font(.title2.bold()).foregroundStyle(Color.brandText)
                HStack(spacing: 12) {
                    statistic(Loc.t("Wörter gesamt"), value: stats.data.totalWords)
                    statistic(Loc.t("Wörter pro Minute"), value: stats.averageWPM)
                    statistic(Loc.t("Serie (Tage)"), value: stats.currentStreak)
                }
                Text(Loc.t("Letzte Diktate")).font(.headline).foregroundStyle(Color.brandText)
                if history.entries.isEmpty {
                    VStack(alignment: .leading, spacing: 8) {
                        Text(Loc.t("Noch keine Diktate")).font(.headline)
                        Text(Loc.t("Was du diktierst, erscheint hier — zum Nachlesen und erneut Kopieren."))
                    }
                    .foregroundStyle(Color.brandSecondaryText)
                } else {
                    ForEach(RecentDictations.groups(history.entries, calendar: .current, limit: 20, date: { $0.date }), id: \.day) { group in
                        VStack(alignment: .leading, spacing: 10) {
                            Text(dayLabel(group.day)).font(.subheadline.bold())
                                .foregroundStyle(Color.brandSecondaryText)
                            ForEach(group.entries) { entry in RecentDictationRow(entry: entry) }
                        }
                    }
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 28).padding(.top, 42).padding(.bottom, 28)
        }
        .background(Color.shoutWindow)
    }

    private func statistic(_ title: String, value: Int) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(value.formatted()).font(.system(size: 30, weight: .bold)).monospacedDigit()
                .foregroundStyle(Color.shoutLive).lineLimit(1).minimumScaleFactor(0.6)
            Text(title).font(.system(size: 12)).foregroundStyle(Color.brandSecondaryText)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(16).background(RoundedRectangle(cornerRadius: 12).fill(Color.shoutPanel))
    }

    private func dayLabel(_ date: Date) -> String {
        if Calendar.current.isDateInToday(date) { return Loc.t("Heute") }
        if Calendar.current.isDateInYesterday(date) { return Loc.t("Gestern") }
        return date.formatted(.dateTime.day().month(.wide).year().locale(Locale(identifier: Loc.isGerman ? "de_DE" : "en_US")))
    }
}

private struct RecentDictationRow: View {
    let entry: DictationHistory.Entry
    @State private var copied = false
    @State private var confirmation: Task<Void, Never>?

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text(entry.date, format: .dateTime.hour().minute())
                    .font(.system(size: 12, design: .monospaced))
                    .foregroundStyle(Color.brandSecondaryText)
                Spacer()
                Button(Loc.t(copied ? "Kopiert" : "Kopieren")) {
                    NSPasteboard.general.clearContents()
                    copied = NSPasteboard.general.setString(entry.text, forType: .string)
                    confirmation?.cancel()
                    confirmation = Task { @MainActor in
                        do { try await Task.sleep(for: .seconds(1.5)) } catch { return }
                        copied = false
                    }
                }
                .buttonStyle(ConsoleButtonStyle())
            }
            Text(entry.text).font(.system(size: 14)).foregroundStyle(Color.brandText)
                .textSelection(.enabled)
                .fixedSize(horizontal: false, vertical: true)
                .frame(maxWidth: .infinity, alignment: .leading)
        }
        .padding(16).background(RoundedRectangle(cornerRadius: 12).fill(Color.shoutPanel))
        .onDisappear {
            confirmation?.cancel()
            confirmation = nil
            copied = false
        }
    }
}
