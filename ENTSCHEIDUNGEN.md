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
