import SwiftUI

/// Farbwelt nach KI-AffAIrs-Designkit V23 (A-011): dunkler Grund, Orange als
/// „live"/Aktiv-Akzent, Teal für Marke und ruhige Hervorhebung.
/// Namen `shout…` bleiben, damit Upstream-Code ohne Umbau weiterläuft.
extension Color {
    static let brandText = Color(white: 0.94)
    static let brandSecondaryText = Color(white: 0.64)

    /// „live"-Signalfarbe: KI-AffAIrs-Orange #F47700 — Aufnahme, aktive Schalter, Lern-Akzent.
    static let shoutLive = Color(red: 0.957, green: 0.467, blue: 0.0)
    /// Teal #00939D für Flächen und Linien.
    static let brandTeal = Color(red: 0.0, green: 0.576, blue: 0.616)
    /// Teal als Schrift #4BBCC6 (Teal-Flächenfarbe ist für Text zu dunkel).
    static let brandTealText = Color(red: 0.294, green: 0.737, blue: 0.776)
    /// Panel-Fläche #212121.
    static let shoutPanel = Color(red: 0.129, green: 0.129, blue: 0.129)
    static let shoutPanelHi = Color(red: 0.165, green: 0.165, blue: 0.165)
    /// Vertiefte Flächen (Inset).
    static let shoutInset = Color(red: 0.082, green: 0.082, blue: 0.082)
    /// Fenster-Hintergrund: Grund #1A1A1A.
    static let shoutWindow = Color(red: 0.102, green: 0.102, blue: 0.102)
    /// Seitenleisten-Hintergrund (etwas dunkler als der Grund).
    static let shoutSidebar = Color(red: 0.078, green: 0.078, blue: 0.078)
}

/// Wortmarke „VoiceAffAIrs": „AI" in Orange, der Rest in Teal (Designkit-Regel).
struct BrandWordmark: View {
    var size: CGFloat = 20

    var body: some View {
        HStack(spacing: 0) {
            Text("VoiceAff").foregroundStyle(Color.brandTealText)
            Text("AI").foregroundStyle(Color.shoutLive)
            Text("rs").foregroundStyle(Color.brandTealText)
        }
        .font(.system(size: size, weight: .bold))
        .accessibilityElement(children: .ignore)
        .accessibilityLabel("VoiceAffAIrs")
    }
}

/// Approved logo, unchanged; the product name always occupies a single line.
struct BrandIdentity: View {
    var size: CGFloat = 20
    var horizontal = false
    var body: some View {
        let layout = horizontal ? AnyLayout(HStackLayout(spacing: 12)) : AnyLayout(VStackLayout(spacing: 8))
        layout {
            Image("BrandLogo").resizable().scaledToFit()
                .frame(width: 64, height: 67)
                .accessibilityHidden(true)
            Text(Loc.t("VoiceAffAIrs"))
                .font(.system(size: size, weight: .bold))
                .foregroundStyle(Color.brandTealText)
                .lineLimit(1).minimumScaleFactor(0.75)
                .fixedSize(horizontal: true, vertical: false)
        }
    }
}
