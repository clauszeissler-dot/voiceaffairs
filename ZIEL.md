# Projektziel: VoiceAffAIrs

- Stand: 26.11.2026
- Owner: Claus Zeißler
- Lebensdauer: dauerhaftes Werkzeug zur Eigennutzung (Fork von shout., GPL-3.0, kein Verkauf)
- Outcome: Claus diktiert am Mac und am Mini-PC lokal mit seiner eigenen Fassung „VoiceAffAIrs“, ohne dass ein Update des Originals den Fork überschreibt.
- Ausgangswert: 26.11.2026 laufen beide Builds, zeigen aber „shout.“ und suchen am Mac Updates beim Original (LiLoLama/shout).
- Zielwert und Zeitraum: bis 30.11.2026 Name „VoiceAffAIrs“ sichtbar, eigene Bundle-ID, keine Update-Quelle des Originals; Messung per Info.plist-Prüfung und Sichtprüfung.

## Nutzerablauf und Abnahme

- Nutzerablauf: Claus startet VoiceAffAIrs, drückt die Diktiertaste, spricht, der Text erscheint am Cursor.
- Sichtbares Ergebnis: App heißt überall VoiceAffAIrs; kein Update-Dialog des Originals.
- Vereinbarter Zielort: `/Applications/VoiceAffAIrs.app` (Mac) und `C:\MiniPC-Tools\VoiceAffAIrs\app` (Mini-PC).
- Abschlussnachweis am Zielort: Info.plist ohne `SUFeedURL`, Bundle-ID `com.kiaffairs.voiceaffairs`, Windows-Tests grün, App startet.
- Bereitstellungsumfang: lokaler Build und Installation auf beiden Rechnern. Kein Push, kein öffentliches Release.
- Relevanter Fehler- oder Ablehnungsfall: Ein Appcast oder Release des Originals darf keine Installation auslösen.
- Anforderungen: [AENDERUNGEN.md](AENDERUNGEN.md)

## Umfang und Grenzen

- Erlaubte Datenänderungen und Außenwirkungen: nur lokale App-Dateien und Einstellungen.
- Leitplanken: GPL-3.0 bleibt, Hinweis auf das Original (Liam, LiLoLama/shout) bleibt sichtbar. Upstream-Änderungen sollen weiter übernehmbar sein, deshalb erfolgt das Umbranding per wiederholbarem Skript.
- Nicht gebaut: iPad (zurückgestellt, Claus 26.11.2026 „Fokus auf Produktivität am Rechner“). Android nur als Bubble-Client für Diktat/Meeting (A-007, 28.11.2026); keine Android-Tastatur, keine Sprechertrennung/Zusammenfassung auf dem Handy. Eigener Update-Kanal (erst bei Bedarf).
- Logo seit 26.11.2026 freigegeben (A-021/E-021); Menüleisten-Symbol weiterhin zur Entscheidung offen.
- Aktueller Auftrag A-018/A-020/A-021/A-022: nur dieser Arbeitsbaum und Nachweise unter /tmp; keine Installation, App-Starts/-Stopps, xcodebuild, Commits/Pushes oder globalen Logeinträge. Reviewer übernimmt Build, vollständige Suite und native Abnahme.

## Zieländerungen

| Datum | Anlass / Anforderungs-ID | Änderung | Entscheidungsquelle |
| --- | --- | --- | --- |
| 26.11.2026 | A-006, A-007 | iPad und Android zurückgestellt | Claus im Chat |
| 28.11.2026 | A-007 | Android wieder aufgenommen: Bubble an Textfeldern für Diktat, Umschalten auf Meeting, Rechenarbeit am Mini-PC; keine Tastatur | Claus im Chat („Mehr braucht es nicht.“) |
| 27.11.2026 | A-033, A-034, A-007 | Rechenarbeit für Mitschnitte auf den Mini-PC, Mac und später Android als Clients; Diktatweg wird gemessen und dann entschieden. Android bleibt Ziel für später. | Claus im Chat („von anfang an auch so gedacht … alles auf dem mini läuft“) |

Umsetzung: [PLAN.md](PLAN.md) · Verlauf: [ARBEITSLOGBUCH.md](ARBEITSLOGBUCH.md)
