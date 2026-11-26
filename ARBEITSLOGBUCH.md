# Projekt-Arbeitslogbuch

Ziel: [ZIEL.md](ZIEL.md) · Anforderungen: [AENDERUNGEN.md](AENDERUNGEN.md) · Aktueller Einstieg: [PLAN.md](PLAN.md)

## 25.11.2026
- Anforderungs-IDs: A-001
- Änderungen: Fork auf Stand d27d443 (shout. 1.14.2) am Mac mit Developer ID gebaut und nach `/Applications/VoiceAffAIrs.app` installiert; am Mini-PC Windows-Build (123/123 Tests) unter `C:\MiniPC-Tools\VoiceAffAIrs\app` mit Startmenü und Autostart.
- Versionsbezug: Mini-PC-Agent 63df61c

## 26.11.2026
- Anforderungs-IDs: A-002 bis A-009 erfasst
- Änderungen: Projektdateien angelegt. Sicherheitsbefund: Mac-Updater zeigt auf Appcast und Schlüssel des Originals; der Build vom 25.11. trägt `get-task-allow`.
- Umbranding (A-002 bis A-005, A-009): `tools/rebrand.py` mit Test `tools/test_rebrand.py`. Rot: ModuleNotFoundError, grün: 6/6. Angewendet auf 80 Dateien, `--check` OK. AppDelegate und AboutView: Sparkle nur mit Feed.
- Mac: xcodegen + Release-Build (`-skipMacroValidation`, Developer ID, `CODE_SIGN_INJECT_BASE_ENTITLEMENTS=NO`). Info.plist ohne Feed, Bundle-ID com.kiaffairs.voiceaffairs, ohne get-task-allow, installiert und gestartet.
- Mini-PC: Windows-Teil als Patch angewendet (kein Push), 123/123 Tests, Publish, App ersetzt, läuft in Sitzung 1 als Produkt „VoiceAffAIrs“.
- Nicht gelaufen: Swift-Testsuite (ShoutTests). Sichtprüfung der Oberfläche steht bei Claus aus.
- Nächster Schritt: Claus richtet die App am Mac ein; Symbol (A-008) nach Logo-Freigabe.

## 26.11.2026 – A-010/A-011 Rest-Branding und Farben
- Rot: test_rebrand neue Prüfung (Rest-Namen nicht erkannt) → grün 7/7. `rebrand.py --check` OK.
- Mac Release gebaut (VoiceAffAIrs.app, Signatur ok, kein get-task-allow), installiert, läuft. Windows: Patch am Mini-PC, 123/123 Tests, veröffentlicht, läuft (Sitzung 1).
- Swift-Testsuite nicht ausgeführt; Notizordner-Tests auf neuen Ordnernamen angepasst.
- A-012…A-015 erfasst (Pille mit drei Aktionen, Notizen/Transkripte, Live-Transkription, Transkript-Chat).

## 26.11.2026 – A-012 macOS-Aktionspille (Codex)
- A-012 → E-012: vorhandene Pille mit Diktieren, Notetaker starten/stoppen, Scratchpad und Kürzeln; nicht aktivierendes Panel, Standard rechts mittig/an, vorhandene Positionsspeicherung und bestehende Recorder-/Scratchpad-Wege. Nur Arbeitsbaum; keine Installation, kein App-Start/-Stopp, kein Commit/Push, kein globales Log gemäß Auftrag.
- Rot vor Implementierung: ausführbares isoliertes XCTest-Bundle gegen minimale leere Handler/Labels/Defaults. Ausgabe: `Executed 4 tests, with 13 failures (0 unexpected)`. Davon 12 erwartete fachliche Assertions (Handler, Labels, Defaults); eine zusätzliche Gleitkomma-Assertion zur Geometrie wurde auf Toleranz 0,0001 korrigiert (830.0000000000001 statt 830). Beleg: `pruefung/a012-logic-red.log`.
- Grün: dieselben vier Tests plus vier bestehende NotesFolderTests über Swift-Compiler und `xcrun xctest`, ohne Host-App oder Paketauflösung: `Executed 8 tests, with 0 failures (0 unexpected)`. Beleg: `pruefung/a012-logic-green.log`. Kompiliert wurden PillActions, PillPlacement, PanelPlacement, Localization, NotesFolder und die beiden XCTest-Dateien; XCTest-Framework/Swift-Overlay aus der installierten Xcode-Plattform, Modulcache unter /tmp.
- Vorgeschriebene Befehle: `xcodegen generate` erfolgreich. Beide `xcodebuild test`-Versuche mit `nice -n 10`, `-jobs 4`, Scheme FlowLokal, macOS-Destination, vorgegebenem DerivedData-Pfad, beiden Skip-Validation-Flags, CODE_SIGNING_ALLOWED=NO und only-testing PillActionsTests/NotesFolderTests. Erster Lauf blockiert am nicht beschreibbaren ~/.cache/clang/ModuleCache. Zweiter Lauf mit CLANG_MODULE_CACHE_PATH und SWIFTPM_MODULECACHE_OVERRIDE im erlaubten DerivedData: Paketauflösung blockiert durch `sandbox-exec: sandbox_apply: Operation not permitted`. Kein fachliches Xcode-Testergebnis. Belege: `pruefung/a012-red.log`, `pruefung/a012-green.log`.
- Release: vorgegebener Release-Befehl ebenfalls mit `nice -n 10`, `-jobs 4` und beiden Cache-Variablen: gleicher Sandboxfehler vor Kompilierung (`pruefung/a012-release.log`). `nice` meldet bei allen Aufrufen zusätzlich `setpriority: Operation not permitted`; abgesenkte Priorität war technisch nicht erzwingbar. Keine Sperre umgangen und keine weiteren Buildversuche.
- Weitere Prüfungen: UI-Swift-Typecheck (RecordingIndicator/PillActions/PillPlacement/Theme/Localization) und Syntaxprüfung AppDelegate/SettingsView Exit 0 ohne Ausgabe; actool kompiliert die drei Template-Assets in Assets.car (Sandbox-/Simulator-Diagnostik, keine SVG-Fehler); `git diff --check` ohne Ausgabe. `python3 tools/rebrand.py --check`: `OK: kein Original-Branding, keine Update-Quelle des Originals`. CRA-Aktualisierung: grün, keine Änderungen. S0-Codeprüfung: keine neue Daten-/Netzwerkgrenze; vollständige App-Prüfung wegen Buildblockade offen, keine umfassende Sicherheitsfreigabe behauptet.
- Offene Abnahme: vollständiger Xcode-Test/Release-Build beim Reviewer; native Bedien-/Fokusprüfung und Positionsprüfung nach Neustart erst nach Ende des laufenden Meetings. Schritt 6 bleibt in Arbeit, A-013 unverändert offen.
- Review Claude (26.11.2026 13:01): Schema ist ShoutTests (FlowLokal hat keine Testaktion). Volle Suite 940/0, Release-Build ok. Ergänzt: Aufnahmekarte beim Start über Pille/Taste. Erster Codex-Lauf hing 11:27–12:47 an offener Standardeingabe (`codex exec` immer mit `< /dev/null`). Nicht installiert (Claus testet Meeting).
- A-016 (26.11.2026 14:40–14:58): Ursache per Messprogramm belegt (Stream 48000, Aggregat nominal/actual/gemessen 16000). Rot: SystemAudioRateTests (fehlende Typen) → grün; volle Suite 945 Tests, 1 übersprungen (Gerätetest), 0 Fehler; Gerätetest separat 20,00/20,02 s.
- Beobachtung: Die laufende App hält die Eingabe des Headsets offen (Audio-Assertion), obwohl keine Aufnahme läuft; Ursache ungeprüft.
