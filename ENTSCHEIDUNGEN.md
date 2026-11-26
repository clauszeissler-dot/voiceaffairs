# Entscheidungen und Ergebnisse

Anforderungen: [AENDERUNGEN.md](AENDERUNGEN.md) · Umsetzung: [PLAN.md](PLAN.md) · Nachweise: [ARBEITSLOGBUCH.md](ARBEITSLOGBUCH.md)

Regeln wie in der Vorlage: E-NNN gehört zu A-NNN, Änderungen als datierter Nachtrag.

## E-002 – Mac: keine Updates vom Original
- Problem: Sparkle prüfte täglich den Appcast von LiLoLama/shout mit dessen Schlüssel und hätte den Fork durch das Original ersetzen können.
- Lösung: `tools/rebrand.py` entfernt SUFeedURL und SUPublicEDKey und setzt SUEnableAutomaticChecks auf false. Der AppDelegate startet Sparkle nur, wenn eine SUFeedURL existiert, und blendet ohne Feed den Menüpunkt und den Update-Abschnitt aus.
- Verworfen: Feed auf den eigenen Fork umlenken. Der dortige appcast.xml ist eine Kopie des Originals und würde mit dessen Schlüssel weiter dessen Builds installieren. Ein eigener Schlüssel und Kanal kommen erst bei Bedarf.
- Entscheidung: Claude, 26.11.2026, im Rahmen von A-080 (Claus: Fokus Produktivität am Rechner)
- Live seit: 26.11.2026, /Applications/VoiceAffAIrs.app
- Beleg: AENDERUNGEN A-002
- Offen: Sichtprüfung des Menüs durch Claus. Swift-Testsuite nicht gelaufen.

## E-003 – Windows: keine Updates vom Original
- Problem: Velopack-Updater mit GithubSource LiLoLama/shout.
- Lösung: RepoUrl zeigt auf den Fork. Die App läuft ohnehin ohne Setup, deshalb bleibt der Updater inaktiv.
- Verworfen: –
- Entscheidung: Claude, 26.11.2026
- Live seit: 26.11.2026, C:\MiniPC-Tools\VoiceAffAIrs\app
- Beleg: AENDERUNGEN A-003
- Offen: –

## E-004 – Name VoiceAffAIrs
- Problem: Überall stand „shout.“.
- Lösung: `tools/rebrand.py` ersetzt „shout.“ (ohne folgenden Buchstaben) in Swift, C#, project.yml und Entitlements. Interne Kennungen (shout.exe, shout.startDictation) und der Credit-Link zum Original bleiben. Nach jedem Upstream-Merge `python3 tools/rebrand.py` ausführen.
- Verworfen: Handänderung ohne Skript, weil sie jeden Upstream-Merge zur Handarbeit macht.
- Entscheidung: Claude, 26.11.2026
- Live seit: 26.11.2026, beide Rechner
- Beleg: AENDERUNGEN A-004
- Offen: App-Symbol (A-008).

## E-005 – Eigene Kennungen
- Lösung: Bundle-ID com.kiaffairs.voiceaffairs, App-Group group.com.kiaffairs.voiceaffairs, Schlüsselbund-Dienste com.kiaffairs.voiceaffairs.*. Mikrofon und Bedienungshilfen werden deshalb neu abgefragt.
- Problem: Die Kennungen des Originals hätten Einstellungen und Freigaben mit dem Original geteilt.
- Verworfen: –
- Entscheidung: Claude, 26.11.2026
- Live seit: 26.11.2026
- Beleg: AENDERUNGEN A-005
- Offen: –

## E-009 – Release ohne get-task-allow
- Problem: Der Build vom 25.11. erlaubte das Anhängen eines Debuggers. Ein anderer Prozess desselben Nutzers hätte dadurch Speicher und Schlüssel auslesen können.
- Lösung: Build mit CODE_SIGN_INJECT_BASE_ENTITLEMENTS=NO und Hardened Runtime.
- Verworfen: –
- Entscheidung: Claude, 26.11.2026, DevSecurity develop
- Live seit: 26.11.2026
- Beleg: AENDERUNGEN A-009
- Offen: –

## E-006 – iPad-App
- Problem: Diktat auch auf dem iPad.
- Lösung: noch keine.
- Entscheidung: Claus, 26.11.2026, Chat: zurückgestellt, Fokus Produktivität am Rechner. Signierung später mit bezahltem Entwickler-Account.
- Live seit: noch nicht live
- Offen: Wiederaufnahme durch Claus.

## E-007 – Android-App
- Problem: Es gibt keine Android-Fassung von shout.
- Lösung: noch keine.
- Entscheidung: Claus, 26.11.2026, Chat: zurückgestellt. Bei Wiederaufnahme echte App portieren.
- Live seit: noch nicht live
- Offen: Wiederaufnahme durch Claus.

## E-010 (A-010) Restliche „shout“-Namen
- Problem: Nach dem ersten Umbranding stand „shout“ noch in der Wortmarke, in den Systemeinstellungen/Berechtigungen (Prozessname aus PRODUCT_NAME), im Mitschnitt-Gerät, Notizordner und Backup-Namen.
- Lösung: `tools/rebrand.py` ersetzt diese Namen und meldet jedes sichtbare `"shout"`; PRODUCT_NAME → VoiceAffAIrs. Interne Kennungen (App-Support- und Modellordner, Logs, URL-Schema, Mutex, shout.exe) bleiben, damit Einstellungen und Modelle erhalten bleiben.
- Verworfen: App-Support-Ordner umbenennen (Datenverlust/Migration ohne Nutzen).
- Entscheidung: Claus 26.11.2026 (Auftrag), Umsetzung Claude. Live seit: 2026-11-26 Mac und Mini-PC. Beleg: test_rebrand 7/7, `rebrand.py --check` OK, Windows 123/123, Info.plist CFBundleName VoiceAffAIrs. Offen: Sichtprüfung Claus.

## E-011 (A-011) Farben nach Designkit V23
- Problem: Farben des Originals (Vermillion, Graphit) passen nicht zur Marke.
- Lösung: zentrale Theme-Werte auf KI-AffAIrs-Tokens (Orange #F47700 als Live-Akzent, Teal #00939D/#4BBCC6, Grund #1A1A1A, Fläche #212121); Wortmarke „AI“ orange, Rest Teal. Variablennamen bleiben für Upstream-Merges.
- Verworfen: jede Ansicht einzeln umfärben (Merge-Konflikte).
- Entscheidung: Claus 26.11.2026, Umsetzung Claude. Live seit: 2026-11-26. Beleg: Builds Mac/Windows grün. Offen: Schriften Sora/Inter, Sichtprüfung Claus.
