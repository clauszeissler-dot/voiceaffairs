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
| A-008 | 26.11.2026 Umbranding (A-080) | Eigenes App-Symbol | Symbol aus freigegebenem Logo | offen | 10 | Logo-Freigabe Claus 26.11.2026, Umsetzung mit A-021 |
| A-009 | 26.11.2026 Sicherheitsprüfung | Release-Build ohne Debug-Entitlement `get-task-allow` | `codesign -d --entitlements` ohne get-task-allow | umgesetzt | 3 | codesign 26.11.: 0 Treffer, `--verify --strict` ok |
| A-010 | Claus 26.11.2026 („es steht in der anwendung noch shout und auch in den einstellungen und berechtigungen“) | Kein „shout“ mehr sichtbar: Wortmarke, Systemeinstellungen/Berechtigungen, Mitschnitt-Gerät, Notizordner, Backup-Datei (Mac und Windows) | `rebrand.py --check` erkennt auch diese Stellen und ist leer; installierte App: CFBundleName VoiceAffAIrs | umgesetzt | 5 | 26.11.2026: rebrand.py erkennt/ersetzt Mitschnitt-Gerät, Notizordner, Backup, Tastatur, PRODUCT_NAME; Wortmarke neu. Installiert: CFBundleName/Executable VoiceAffAIrs, Windows 123/123. Bleiben intern: App-Support-/Modellordner, Logs, Mutex, URL-Schema, Windows-Datei shout.exe. Sichtprüfung Claus offen |
| A-011 | Claus 26.11.2026 („die farben passen noch nicht“) | Farben nach KI-AffAIrs-Designkit V23 (Orange #F47700, Teal #00939D, Grund #1A1A1A, Fläche #212121) auf Mac und Windows | Theme-Werte entsprechen den Tokens, Wortmarke „AI“ orange, Rest Teal | umgesetzt | 5 | 26.11.2026: Theme.swift/Theme.cs auf #F47700, #00939D/#4BBCC6, #1A1A1A, #212121; Wortmarke BrandWordmark/DrawWordmark. Schriften Sora/Inter noch nicht eingebettet; Sichtprüfung Claus offen |
| A-012 | Claus 26.11.2026 (Wispr-Flow-Pille) | Pille am Bildschirmrand mit drei Aktionen: Diktat, Notetaker, Scratchpad, je mit Kurzbefehl | Klick auf die Pille zeigt die drei Aktionen, jede startet ihre Funktion | umgesetzt | 6 | E-012; PillActionsTests + NotesFolderTests isoliert: 8/8 grün; UI-Typecheck und Rebrand OK; Review Claude 26.11.2026 außerhalb der Sandbox: Aufnahmekarte/Startton auch beim Start über Pille und ⌃⌥M ergänzt; volle Testsuite 940/0, Release signiert ohne get-task-allow. Nicht installiert, native Abnahme offen; Symbole sind Ersatz (play, book-open, section) |
| A-013 | Claus 26.11.2026 | Notizen, Transkripte und Zusammenfassungen in der App abrufbar | Meeting-Transkript samt Zusammenfassung nach der Aufnahme in der App öffnen | offen | 6 | Grundfunktionen aus dem Original vorhanden, Abnahme durch Claus offen |
| A-014 | Claus 26.11.2026 („live transkription mit unserem lokalen setup“) | Live-Transkription während eines Meetings, lokal | Text erscheint während der Aufnahme mit wenigen Sekunden Verzug, ohne Cloud | offen | 7 | – |
| A-015 | Claus 26.11.2026 („mit den transkripten chatten, live und danach“) | Fragen an ein Transkript stellen, während und nach dem Meeting, lokal | Antwort mit Bezug auf das Transkript, lokales Modell | offen | 7 | – |
| A-016 | Claus 26.11.2026 („aufnamelänge hat nicht gepasst … es kommt immer irgendwas mit zdf raus“, absolut dringend) | Systemton- und Beides-Mitschnitte haben die richtige Länge und Tonlage, auch mit Bluetooth-Headset und bei Moduswechsel | Dateidauer = Uhrzeit ±2 % am Gerät; Wechsel 48↔16 kHz ohne Längenfehler | umgesetzt | 8 | 945 Tests grün + Gerätetest 20,00/20,02 s bei 16 kHz (vorher 99/304 s). Offen: Wechsel mitten in der Aufnahme und 48 kHz am Gerät, Probe durch Claus |
| A-017 | Claus 26.11.2026 („Qualität … zu wispr flow … 2. Lauf ggf verbessern“) | Transkriptqualität: keine Floskeln bei Stille, Vergleich mit Wispr Flow nach A-016, zweiter Lauf falls nötig | Vergleich auf gemeinsamem Ausschnitt desselben Videos, Abweichungen gezählt; Entscheidung zum zweiten Lauf mit Zahlen | offen | 9 | Vergleich vom 26.11. ungültig (Aufnahme defekt) |
| A-018 | Claus 26.11.2026 (Bildschirmaufnahme 13.46.26) | Aufnahme sichtbar: Pille mit Animation wie in der Vorlage und Anzeige in der App (Kachel mit Wellenform und Zeit) | Bei laufender Aufnahme bewegt sich die Pille mit dem Pegel, die App zeigt Zeit und Pegel auf jeder Seite | offen | 10 | – |
| A-019 | Claus 26.11.2026 (Image „extra reiter mit der transkription“) | Während der Aufnahme Transkript und Infos in der App (eigener Reiter oder erweiterte Meeting-Seite) | Text erscheint während der Aufnahme (hängt an A-014) | offen | 11 | – |
| A-020 | Claus 26.11.2026 | Startseite mit letzten Diktaten zum Kopieren, Statistik nach vorne | Beim Öffnen: Wörter gesamt, Tempo, Serie; Liste letzter Diktate mit Kopieren-Knopf | offen | 10 | – |
| A-021 | Claus 26.11.2026 („VoiceAffAIrs gerne mein Logo“, „das icon“, „oben in der Taskbar“) | Claus' Logo statt umbrechender Wortmarke; neues App-Symbol und Menüleisten-Symbol | Kein Umbruch bei kleiner Seitenleiste; Dock-, App- und Menüleistensymbol aus dem Designkit | offen | 10 | Logo-Freigabe Claus 26.11.2026 (entsperrt A-008) |
| A-022 | Claus 26.11.2026 („die brauchen wir alle gar nicht“) | Modelle-Seite zeigt nur benötigte Modelle | Nur eingesetzte bzw. empfohlene Modelle sichtbar, geladene bleiben erhalten | offen | 10 | – |

## Statusregeln

- offen → in Arbeit → umgesetzt → geprüft
- „geprüft“ nur mit beobachtetem Ergebnis und Beleg und E-NNN in ENTSCHEIDUNGEN.md.

## Letzter Abschlussabgleich

- Stand: noch nicht durchgeführt
