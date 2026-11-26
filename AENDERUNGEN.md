# Anforderungen und Änderungswünsche

Zweck: [ZIEL.md](ZIEL.md) · Lösungen: [ENTSCHEIDUNGEN.md](ENTSCHEIDUNGEN.md) · Umsetzung: [PLAN.md](PLAN.md) · Nachweise: [ARBEITSLOGBUCH.md](ARBEITSLOGBUCH.md)

Herkunft: Mini-PC-Agent A-080 (Claus, 25.11.2026: „Das muss auf den Mini und dem Mac … vorbereitet werden“).

| ID | Eingang / Quelle | Anforderung | Abnahmekriterium | Status | Planschritt | Prüfbeleg / Grund |
| --- | --- | --- | --- | --- | --- | --- |
| A-001 | 25.11.2026 Claus (A-080) | Fork auf Mac und Mini-PC bauen und starten | App läuft an beiden Zielorten | umgesetzt | 0 | Mini-PC-Agent Commit 63df61c |
| A-002 | 26.11.2026 Umbranding (A-080) | Mac: keine Updates vom Original | Info.plist ohne SUFeedURL/SUPublicEDKey, Updater nicht gestartet, kein Update-Menüpunkt | umgesetzt | 1 | Build 26.11.: PlistBuddy SUFeedURL/SUPublicEDKey fehlen, SUEnableAutomaticChecks=false; Updater startet nur mit Feed (AppDelegate) |
| A-003 | 26.11.2026 Umbranding (A-080) | Windows: keine Updates vom Original | Updater zeigt nicht mehr auf LiLoLama/shout | umgesetzt | 1 | Mini-PC: RepoUrl = Fork; App läuft ohne Velopack-Setup (IsSupported=false) |
| A-004 | 26.11.2026 Umbranding (A-080) | Sichtbarer Name „VoiceAffAIrs“ auf Mac und Windows, wiederholbar nach Upstream-Merge | Skript `tools/rebrand.py` idempotent, Tests grün, keine Oberflächentexte mit „shout.“ | umgesetzt | 2 | `tools/test_rebrand.py` 6/6, `rebrand.py --check` OK, Windows 123/123, Produktname VoiceAffAIrs |
| A-005 | 26.11.2026 Umbranding (A-080) | Eigene Bundle-ID, App-Group und Schlüsselbund-Dienst | Bundle-ID `com.kiaffairs.voiceaffairs` in der installierten App | umgesetzt | 2 | /Applications/VoiceAffAIrs.app: com.kiaffairs.voiceaffairs |
| A-006 | 25.11.2026 Claus | iPad-App (bezahlter Entwickler-Account) | – | zurückgestellt | – | Claus 26.11.2026: Fokus Rechner |
| A-007 | 25.11.2026 Claus | Android als echte App portieren | – | zurückgestellt | – | Claus 26.11.2026: Fokus Rechner |
| A-008 | 26.11.2026 Umbranding (A-080) | Eigenes App-Symbol | Symbol aus freigegebenem Logo | blockiert | – | Logo-Freigabe von Claus fehlt |
| A-009 | 26.11.2026 Sicherheitsprüfung | Release-Build ohne Debug-Entitlement `get-task-allow` | `codesign -d --entitlements` ohne get-task-allow | umgesetzt | 3 | codesign 26.11.: 0 Treffer, `--verify --strict` ok |

## Statusregeln

- offen → in Arbeit → umgesetzt → geprüft
- „geprüft“ nur mit beobachtetem Ergebnis und Beleg und E-NNN in ENTSCHEIDUNGEN.md.

## Letzter Abschlussabgleich

- Stand: noch nicht durchgeführt
