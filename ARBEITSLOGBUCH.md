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

## 26.11.2026 – A-018/A-020/A-021/A-022 und A-008 (Codex)
- Ergebnis im Arbeitsbaum: gemeinsame Meeting-Pegelbalken in Pille und Sidebar samt Pause/Reduce Motion, Timer und Meeting-Navigation; neue Startseite (Standard) mit vorhandenen StatsStore-Werten und letzten 20 ungekürzten/kopierbaren Diktaten; Original-Logo statt Wortmarke, App-Icons reproduzierbar; persistenter Modellfilter für Kataloge und gescannte Funde. Kein zweiter Aufnahmeweg. Menüleisten-Symbol nach ausdrücklichem Auftrag unverändert; dessen Teil von A-021 bleibt zurückgestellt.
- Geänderte Swift-Dateien: `DashboardPresentation.swift`, `MeetingWaveformView.swift`, `StartView.swift` (neu); `DashboardView.swift`, `RecordingIndicator.swift`, `AppDelegate.swift`, `ModelsView.swift`, `Theme.swift`, `Localization.swift`, `AboutView.swift`, `OnboardingView.swift`. Weitere Dateien: `DashboardPresentationTests.swift`, `project.yml` (Logik im Testtarget), `tools/test_dashboard_logic.sh`, `tools/make_brand_icon.py`, `tools/test_brand_icon.py`; `BrandLogo.imageset`, `StartPageIcon.imageset` (byteidentisches Lucide play.svg), sieben AppIcon-PNGs und `Resources/LUCIDE.md`; ZIEL/Anforderungen/Plan/Entscheidungen und dieses Projektlog.
- Rot vor Produktivlogik: Minimalbaseline unter `/tmp/voiceaffairs-ui-tests/Baseline.swift`; 4 XCTest-Fälle mit 6 erwarteten fachlichen Assertionfehlern (Filter, Gruppierung, Wellenbewegung). Separater Dauerformatter-Schritt rot: 5 Tests / 2 erwartete Fehler. Belege: `red.log`, `duration-red.log` im selben /tmp-Ordner. Kein Compilerfehler als fachlicher Rot-Nachweis gezählt.
- Grün: `zsh tools/test_dashboard_logic.sh` kompiliert echte pure Produktivlogik und XCTest mit swiftc, führt xcrun xctest aus; finale Ausgabe `Executed 5 tests, with 0 failures (0 unexpected)`, einschließlich Mitternacht, Sortierung, Limit, Pause, Reduce Motion und ungültigen Pegeln/Dauern. Ausgabe und genauer temporärer Bundlepfad: `/tmp/voiceaffairs-ui-tests/final-logic.log`. Kein Host-App-Start und keine Paketauflösung.
- Icon-TDD: zuerst transparente Minimalimplementierung, erwarteter Pixel-Assertionfehler für fehlende Platte (`icon-red.log`), danach `python3 tools/test_brand_icon.py`: 1 Test / 0 Fehler (`icon-green.log`). Alle zehn Katalogeinträge / sieben PNG-Größen kontrolliert; 1024px-Master im lokalen Bildwerkzeug angesehen. Quelllogo byteidentisch, SHA-256 `c66ab4a53f15c069b8a4ec632673a6cdc598dddb7b0f092a2b28cddd21ac8266`. Logo 483×502 unvergrößert, 824px-Platte #1A1A1A mit transparentem Rand, kein Schatten.
- Typ-/Syntaxprüfung: tatsächliche Quellen Theme, MeetingWaveformView, RecordingIndicator und pure Abhängigkeiten plus originaler AppDelegate-CombineLatest-Bindungsausschnitt mit isoliertem MeetingRecorder-Typstub: swiftc -typecheck Exit 0 ohne Ausgabe (`wave-typecheck.log`). Exakte Gesamt-View-Prüfung blockiert durch SwiftUI.State-Makroprozess (`sandbox-exec: sandbox_apply: Operation not permitted`, `typecheck.log`); keine Sperre deaktiviert. Zusätzliche StartView-Diagnosekopie mit explizitem State-Backing statt Makro: Exit 0 ohne Ausgabe (`start-diagnostic-typecheck.log`), kein Ersatz für Originalbuild. Alle elf betroffenen Swift-Quelldateien mit swiftc -frontend -parse: Exit 0 (`parse.log`). Models/Dashboard/About/Onboarding benötigen Reviewer-Typprüfung im Vollbuild.
- Weitere Nachweise: `python3 -m unittest discover -s tools -p 'test_rebrand.py'`: 7/7 grün. `python3 tools/rebrand.py --check`: `OK: kein Original-Branding, keine Update-Quelle des Originals` (`rebrand.log`). `git diff --check`: sauber. CRA-update gemäß Bereichs-AGENTS: grün, keine Änderungen (`cra.log`). S0: keine neue Netzwerk-/Auth-/Datenlöschgrenze, keine Geheimnisse oder Nutzerdaten in Tests; vollständige App-Freigabe nicht behauptet.
- Abschlussabgleich 2026-11-26 15:10 CET: A-008/A-018/A-020/A-021/A-022 umgesetzt, komponentenweise geprüft; bewusst nicht auf vollständig „geprüft“ gesetzt. Offen beim Reviewer: Vollbuild/volle Suite, native Animation bei Stille/Pause/Reduce Motion, Pille weiter drei Aktionen, Sidebar auf jeder Seite, Logo-/Fensterlayout, langer Text/Kopieren (auch Bestätigungsreset nach Wegscrollen) und persistenter Modellschalter/Cacheerkennung. Keine App gestartet/beendet/installiert, kein xcodebuild, kein Commit/Push und kein globaler Arbeitslogbucheintrag gemäß Nutzerauftrag.
- Review Claude 15:13: Codex-Stand (A-018/A-020/A-021/A-022) durchgesehen, App-Symbol angesehen; volle Suite grün inkl. DashboardPresentationTests und Gerätetest in Stille; Release signiert, 0× get-task-allow. Version 2 noch nicht installiert; native Sichtprüfung offen.

## 26.11.2026 – A-017 Erkennungstest (Claude)
- 5 Kursvideos lokal ohne Netzwerk transkribiert: 8,2 % Abweichung zum Plattform-Transkript, 0 Floskeln, keine Auslassung über 4 Wörter. Details E-017.
- Neuer Befund A-023: Rückfall auf das lokale Modell lädt nicht. Nicht behoben.
- Testdateien aus dem Aufnahmeordner entfernt, keine Installation.

## 26.11.2026 – Sitzungsabschluss (Claude)
- A-001 bis A-023 abgeglichen; A-021 auf „in Arbeit“ (Menüleisten-Symbol offen), nichts als geprüft markiert.
- Version 2 und Testprogramm aus dem temporären Ordner nach pruefung/ gesichert (Signatur der entpackten App geprüft).
- Prüfungen 22:49: test_asr_compare 5/0, test_rebrand 7/0, rebrand --check OK; seit Commit 5bac0d7 nur Doku und tools/ geändert, daher kein neuer Xcode-Lauf. Kein Verify-Befehl im Projekt hinterlegt.

## 2026-11-27 10:20 – A-026: Audiofehler nach Mitschnitt-Stopp untersucht (nur lesend, Aufnahme von Claus lief)
- Meldung: `kAudioUnitErr_TooManyFramesToProcess: inFramesToProcess=882, mMaxFramesPerSlice=512`, 50/s von 09:53:10,82 bis 09:57:05, ca. 11.700 Stück. Endete erst, als um 09:57:04 ein neuer Klick einen Gerätewechsel auslöste.
- Ablauf: 09:53:10,41 `teardown()` greift auf `engine.inputNode` zu → neue AUHAL wird erzeugt und von Gerät 160 (Headset-Ausgang) auf 171 (Aggregat) umgestellt → 09:53:10,73 Konfigurationswechsel an der SoundCues-Engine (0x…c460) → 09:53:10,79 `SoundCues.play(.stop)` startet diese Engine im veralteten Zustand.
- Folge: Jeder Renderzyklus schlägt fehl, der Stopp-Ton erreicht nie `.dataPlayedBack`, der Rückruf, der die Engine pausiert, kommt nie → Engine hält das Headset 4 min aktiv. SoundCues behandelt `AVAudioEngineConfigurationChange` nicht.
- Hypothese, unbelegt: hängt mit der Beobachtung „Headset-Eingang offen“ zusammen.
- Lösungsvorschlag: in SoundCues auf Konfigurationswechsel reagieren (Engine neu verbinden) und Pause per Zeitlimit absichern; in `teardown()` `inputNode` nur anfassen, wenn er benutzt wurde. Erst Regressionstest, dann Fix.

## 2026-11-27 10:20–10:58 – A-024, A-025, A-026 umgesetzt (Claude; Zeiten aus Commits f62e1ec 10:49 und 2bbfc50 10:58)
- Auftrag Claus: „dann mach die änderungen“; Stopp-Ton am 27.11. 09:53 nicht gehört (bestätigt die Ursache von A-026).
- Security Contract S0: nur lokale Audio- und Oberflächenlogik, keine neue Vertrauensgrenze, keine Daten nach außen, keine neuen Abhängigkeiten.
- A-026: AudioStopCleanupTests rot (7 Assertion-Fehler) → grün; Recorder fasst `inputNode` nur bei `.microphone` an; SoundCues mit Neuverbinden nach Konfigurationswechsel und Pause per Zeitlimit. Commit f62e1ec.
- A-024/A-025: MeetingFeedbackTests rot (11 Fehlschläge) → grün; Notetaker ohne Karten, Pille mit Teal-Welle und Hinweistext, Kachel in der Seitenleiste.
- Volle Suite: 963 Tests, 1 übersprungen, 0 Fehler (pruefung/a024-a026-suite.log). App-Build Debug ok, Release-Build mit Developer ID für Version 3 läuft.
- Nicht installiert (Claus nimmt gerade ein Meeting mit der laufenden App auf).
- 11:13 Version 3 Release-Build mit Developer ID (Team ZWT6395G7Q, Hardened Runtime): `codesign --verify --strict --deep` ok, get-task-allow 0, SUFeedURL/SUPublicEDKey fehlen, Bundle-ID com.kiaffairs.voiceaffairs, Name VoiceAffAIrs, `rebrand.py --check` OK. Archiv `pruefung/install-v3/VoiceAffAIrs-v3-20261127.zip` entpackt und erneut verifiziert (pruefung/v3-gates.log). Nicht installiert.

## 2026-11-27 11:25–11:45 – A-017 Wispr-Abgleich, A-028 Laufzeit, A-027 umgesetzt (Claude)
- Mitschnitt „Meeting 2026-11-27 11-09“ (Version 1, Beides): 3873,7 s. Stopp 11:09:50, Transkript-JSON 11:25:36, also 15:46 min für 64:34 min Ton. Um 11:21 lief bereits die Zusammenfassung (Gemma 4). Die Aufteilung je Stufe ist nicht gemessen, die App protokolliert keine Stufenzeiten.
- Wispr-Referenz lokal aus `refined.ndjson` (ohne Abtippen, ohne Inhalt im Repo). Versatz 184,0 s (Median aus 571 Treffern, Streuung 3,1 s). Gemeinsamer Ausschnitt 64,5 min, Wispr 9.986 Wörter, App 9.495.
- Abweichung zu Wispr gesamt 27,4 %, 0 Floskeln, keine Lücke über 20 s (trotz Builds während der Aufnahme). Deutsche Abschnitte (0–10 min, Englischanteil ≈ 10 %): 8,1–8,4 %. Englische Abschnitte: 20–31 %, Abschnitt 60–64 min 89,8 % (Englischanteil Wispr 96 %, App 15 %): Die App übersetzt Englisch ins Deutsche → A-029.
- Wispr ist keine Wahrheit, nur Referenz. Die 8 % in Deutsch passen zur Kursvideo-Messung (8,2 %).
- A-027: Tests rot→grün, Suite 966/0, Build ok.

## 2026-11-27 11:55–12:30 – A-030 Ausgangslauf (Lauf 1), A-029 umgesetzt (Claude)
- Lauf 1 (Release-Build, Code ohne Erkennungsänderung, Sprache fest „de“), Prüfsatz: Probe 4:23 und Meeting 64:34. Modelle laden: Erkennung 6 s, Zusammenfassung 3 s.
- Zeiten Meeting (3874 s Ton): Erkennung 253 s, Sprecher 14 s, Zusammenfassung 362 s, gesamt 628 s (Echtzeitfaktor 0,16). In der App am Vormittag waren es 946 s, damals parallel zu Builds.
- Zeiten Probe (264 s Ton): Erkennung 149 s, Sprecher 9 s, Zusammenfassung 50 s, gesamt 208 s. Erkennung im ersten Auftrag langsam (vermutlich Modell-Erstlauf/Kompilierung, unbelegt).
- Wiederholbarkeit: nicht identisch. Probe 0,2 % Abweichung zum Vorlauf, Meeting 6,6 %, konzentriert in englischen Abschnitten (50–64 min). Deutsch 0–10 min: 2 abweichende Stellen.
- Messmethode korrigiert: Fenster je 5 min zuerst nach Segmentstart → Grenzartefakte (bis 8 %). Jetzt Gesamtabgleich und danach Aufteilung nach Referenzzeit (Test rot→grün).
- Gegen Wispr (Gesamtabgleich): Deutsch 11,0 % (Fenster 0–10 min 7,1–7,7 %, 40–45 min 18,6 %), Englisch 30,6 %, gesamt 25,2 %; Englischanteil der App in englischen Abschnitten 73 % (Wispr ≥ 75 %); Abschnitt 60–64 min: 23 % statt 96 %.
- A-029: eigene Mitschnitt-Sprache `fileTranscriptionLanguage` (Standard: Originalsprache je 30-s-Fenster), Diktat unverändert. FileLanguageTests rot (fehlender Typ) → grün; Prüfmodus nimmt `-schlüssel wert` als Laufeinstellung (Test rot → grün). Suite 978/0.
- 12:13–12:24 Lauf 2 (Originalsprache je Fenster): Meeting gegen Wispr gesamt 9,0 % (Lauf 1: 25,2 %), Deutsch 9,3 %, Englisch 9,8 %, 40–45 min 13,3 %, Englischanteil 92 %. Zeiten Meeting: Erkennung 208 s, Sprecher 13 s, Zusammenfassung 336 s, gesamt 557 s (Faktor 0,14). Probe: Erkennung 24 s statt 149 s. Der langsame erste Auftrag in Lauf 1 war Erstlauf-Aufwand, im zweiten Lauf verschwunden (Ursache unbelegt, vermutlich Modell-Kompilierung im Cache). Zusammenfassung ist jetzt mit 60 % der größte Zeitblock.
- A-032 Passage 40–45 min (Lauf 1): 4 Sprecher, 12 Sprecherwechsel (0–10 min: 1–2 Sprecher, 0–1 Wechsel); Fehler überwiegend ersetzte Wortgruppen (3–9 Wörter: 62, 10+: 18), dazu übersetzte englische Einwürfe. Nach A-029 von 18,6 auf 13,3 % gesunken.

## 2026-11-27 12:40–13:20 – A-033 Machbarkeit Mini-PC (Claude)
- Mini-PC (lesend geprüft): AMD Ryzen AI Max+ 395, 16 Kerne/32 Threads, Radeon 8060S, 64 GB RAM (36 GB frei), Windows 11 Pro. whisper.cpp 96ec4d9 mit whisper-server, Modell large-v3-turbo q5_0; Ollama qwen3.5:35b-a3b/27b.
- Neuer Ordner `C:\MiniPC-Tools\voiceaffairs-qs` (eingang, ausgabe). whisper-server und Ollama nur an 127.0.0.1. Kein Dienst, keine Portfreigabe.
- `server/va_worker.py` (Tests 9/9): Stücke ≤ 28 s an Stillen, Sprache je Stück, Protokoll mit denselben Prompts wie die App (immer Deutsch).
- Mini-PC Lauf 1 (q5_0, Stücke, ohne Sprechertrennung): Meeting 64,5 min in 269 s (Erkennung 109 s, Protokoll 160 s) gegen Mac 557 s. Gegen Wispr gesamt 12,2 % (Mac Lauf 2: 9,0 %), Deutsch 12,8 %, Englisch 10,1 %; Sprachen je Stück: 57 de, 95 en, 1 pt. Probe 4:23 in 57 s; Abweichung zum Mac 8,4 %. Protokoll Englischanteil 4 %.
- Kriterium ≤ 9 % nicht erfüllt → Varianten: A q5_0 mit zweitem Lauf je Sprachabschnitt; B/C unkomprimiertes large-v3-turbo und large-v3 (Download mit SHA256 gegen Hugging-Face-LFS-Kennung).
- Hinweis: Ein per Start-Process aus SSH gestarteter Download endete mit der SSH-Sitzung, daher Download in offener Sitzung.
- 13:20–14:20 Varianten am Mini-PC (Meeting 64,5 min, gegen Wispr; Mac Lauf 2: 9,0 % gesamt / 9,3 % Deutsch / 9,8 % Englisch):
  - A q5_0 + zweiter Lauf je Sprachabschnitt (lange Form mit fester Sprache): 12,8 / 12,2 / 13,0 %, Erkennung 243 s → verworfen.
  - B large-v3-turbo unkomprimiert, Stücke ≤ 28 s: 11,2 / 11,9 / 9,4 %, 136 s → bester Mini-PC-Stand.
  - C large-v3 unkomprimiert: 11,5 / 13,2 / 10,6 %, 300 s → verworfen (doppelte Zeit ohne Gewinn).
  - D wie B + Schluss des vorigen Textes als Prompt: 19,0 / 12,2 / 13,6 %. Gesamt über beiden Teilwerten heißt, die gemischten Abschnitte laufen aus dem Ruder (Muster wie im App-Kommentar zu Prompts: Audio wird übersprungen) → verworfen, kein Prompt-Zusammenhang. A nutzt in der langen Form denselben Mechanismus.
  - Gegencheck echte deutsche Referenz (5 Kursvideos, 4.620 Wörter, Plattform-Transkript): B 10,6 % gegen Mac 8,2 % → die deutsche Lücke von ca. 2,4 Punkten ist echt, keine Wispr-Eigenheit.
  - Beam-Suche 5 auf der GPU (Vulkan): whisper-server stürzt beim Dekodieren ab (bekannt als L-MINIPC-005). Auf der CPU: 27 min Ton brauchen über 10 min, für Meetings zu langsam (Messung läuft).
- Kursmaterial nur auf eigenen Geräten (Mac-Scratchpad, Mini-PC `voiceaffairs-qs\kurs`), wird nach der Messung gelöscht.
- 14:20–14:50 Beam 5 auf CPU (Kursclips): 10,3 % statt 10,6 %, Erkennung etwa zehnmal langsamer (Faktor ca. 0,43) → verworfen.
  - E am Stück, feste Sprache, ohne Text-Zusammenhang (`-mc 0`), Kursclips: 9,5 % (Mac 8,2 %, B 10,6 %), 5–8 s je Clip. Die Stücke ≤ 28 s kosteten also gut 1 Punkt.
  - F Meeting: Stücke nur zur Spracherkennung, dann Abschnitte gleicher Sprache am Stück mit `-mc 0`: gesamt 10,7 % (B 11,2, Mac 9,0), Deutsch 11,8 %, Englisch 9,5 %, Erkennung 204 s + 72 s.
  - Kursmaterial am Mini-PC und im Scratchpad gelöscht.

## 2026-11-27 15:00–16:00 – Modellvergleich am Mini-PC (Claude, Auftrag „lass uns die modelle bitte testen“)
- Parakeet-tdt-0.6b-v3 int8 (sherpa-onnx, CPU, bereits aus Mini-PC-Agent A-052): Kursclips 9,6 % (28-s-Stücke) / 9,1 % (120 s); Meeting 19,7 % (Deutsch 16,4 %, Englisch 22,6 %, Abschnitt 10–15 min 238 fehlende Wörter), Erkennung 173 s → für Meetings ungeeignet. Ein Stapel mit 33 Dateien lieferte nichts zurück, deshalb Gruppen zu 8.
- Bereinigungslauf (qwen3.5:35b-a3b, Zeile für Zeile, Schutz: gleiche Zeilennummern, ≥ 50 % Wortüberdeckung je Richtung): Kursclips 9,5 → 9,6 %, 17 von 584 Zeilen geändert, 3:51 min für 27 min Ton → kein Gewinn ohne Wörterbuch-Begriffe.
- Auswertung: lange Segmente werden für den Versatz-Abgleich anteilig geteilt (Test rot→grün), Ergebnisse früherer Läufe unverändert.
- Deutsch-Modell primeline/whisper-large-v3-turbo-german (Apache-2.0): Original-Safetensors geladen (SHA256 ok, Repo-Stand 9e7012dad924), Umwandlung nach ggml von der Claude-Code-Sicherheitsprüfung blockiert (heruntergeladenes Skript convert-h5-to-ggml.py aus ggml-org/whisper.cpp 79b1191; gelesen: nur lokale Dateien, kein Netz). Freigabe Claus offen. Fertige ggml-Fassungen Dritter bewusst nicht verwendet (Lieferkette).
- Kursmaterial am Mini-PC und im Scratchpad wieder gelöscht.
- 16:00–16:40 Nachtrag auf Hinweis Claus („Ich sehe hier jetzt nicht den Test von Mistral“): Voxtral und Canary waren angekündigt, aber nicht getestet und nicht als offen benannt (Fehler im Bericht).
  - Voxtral-Mini-3B-2507 (ggml-org GGUF Q4_K_M + mmproj Q8_0, SHA256 ok) über Ollamas llama-server 0.9.0-dev (6c01da627), GPU. Die Anweisung „Transcribe …“ bzw. `lang:de[TRANSCRIBE]` lieferte Antworten statt Transkript; mit einer deutschen Wortlaut-Anweisung wird korrekt transkribiert (Test 9/9 → 11/11).
  - Kursclips: 120-s-Stücke 38,6 % (bis 414 von 985 Wörtern fehlen), 30-s-Stücke 41,8 %, Erkennung 72–163 s je 5-min-Clip (Faktor ca. 0,3) → in dieser Laufzeit unbrauchbar, Meeting nicht mehr gemessen. Ob eine neuere llama.cpp-Laufzeit besser ist, ist ungeprüft.
  - Canary-1b-v2 noch nicht getestet.
  - Kursmaterial wieder gelöscht.
- 16:45–17:15 Canary (Auftrag „mach noch den test mit canary“): canary-1b-v2 ONNX int8 (istupakov, Stand 5ebc1520cef7, SHA256 ok, CC-BY-4.0) über onnx-asr 0.12.0 (MIT) in eigener venv `voiceaffairs-qs\venv-canary`, CPU. Sprache je 28-s-Stück aus Whisper turbo (Canary hat keine eigene Spracherkennung), Kursclips fest Deutsch.
  - Kursclips 10,1 % (Erkennung 25–42 s je 5-min-Clip). Meeting gesamt 13,5 %, Deutsch 14,0 %, Englisch 12,0 %, Erkennung 490 s inklusive Whisper-Spracherkennung → schlechter als Whisper F (10,7 %), verworfen.
  - canary-180m-flash (sherpa-onnx) nicht getestet: kleinere Fassung desselben Ansatzes, der schon mit 1b verliert.
  - Die Canary-Anbindung (`recognize_canary`, `va_canary.py`) ist nur an echten Läufen geprüft, ohne Unit-Test (Experiment).
  - Kursmaterial wieder gelöscht.

## 2026-11-27 18:10–20:05 – Weitere Modelle am Mini-PC (Claude, Auftrag „Dann testen bitte umfassende auf dem minipc“)
- Recherche vorab: Wispr nutzt das eigene Modell Canto-2 (Hersteller: 4,5 % Deutsch auf Lesesprache), Voicely nutzt ElevenLabs (Cloud, EU) plus Nebius für die Textaufbereitung.
- Laufzeit NVIDIA NeMo-Speech.cpp 0.3.0 (offizielle Windows-Vulkan-Fassung, SHA256 gegen SHA256SUMS ok). Modelle offiziell von nvidia auf Hugging Face, SHA256 ok: nemotron-3.5-asr-streaming-0.6b q8_0, Nemotron-3.5-Transcribe-30B-A4B IQ4_NL + Encoder F16 (22 GB, 54 min Download).
- Stapelbetrieb von nemo-speech stürzt bei gemischten Stücklängen ab (GGML_ASSERT ne1 == ne11) → `--no-batching`.
- Nemotron 3.5 ASR Streaming 0.6B: Meeting 19,7 % (600-s-Stücke) / 19,1 % (28 s, Deutsch 26,1 %), Kursclips 13,6 % (160 ms), 12,3 % (größter Vorlauf) → für Meeting und Diktat verworfen.
- Nemotron 3.5 Transcribe 30B-A4B (Vulkan, 60 s Ton in 30 s inkl. Laden; Meeting ca. 200 s): Ohne Anweisung übersetzt es Teile ins Englische (Kursclip k0: 32 % englische Wörter, 29,5 %). Mit „Readable text“-Anweisung Kursclips 7,4 %, mit wörtlicher Anweisung 9,5 %. Meeting 19,2–24,9 %: einzelne 5-min-Fenster 5–7 %, andere 40–59 % (gemischte Abschnitte ins Englische übersetzt, Text ausgelassen). Wortzeiten bei langen Stücken unvollständig → Rückfall auf den Stücktext (Test rot→grün). Für Meetings vorerst verworfen: zu unzuverlässig.
- Qwen3-ASR-1.7B (Apache-2.0, offizielle Gewichte, qwen-asr 0.0.6, torch 2.15 CPU): Kursclips 7,1 % (bester Wert bisher, Mac 8,2 %), Meeting 12,2 % (Deutsch 13,9 %, Englisch 12,4 %), CPU sehr langsam (Meeting 1.451 s).
- Qwen3-ASR über llama.cpp b12816 (ggml-org GGUF BF16, SHA256 ok): llama-mtmd-cli läuft auf Vulkan, llama-server stürzt auf Vulkan bei jeder Audio-Anfrage ohne Meldung ab (CPU geht).
- Diktat-Antwortzeit am Mini-PC (5/10/20 s Ton, zweiter Durchgang): Whisper turbo GPU 0,27/0,35/0,48 s; Qwen CPU 0,83/2,02/3,84 s. Netz Mac → Mini-PC (Tailscale) 1,4 ms.
- Nicht getestet: Cohere Transcribe (Modell gesperrt, braucht Claus' Hugging-Face-Zugang), Gemma 4 (laut Bericht nur 30-s-Stücke, englische Meetings 41 % → nicht sinnvoll), Voxtral Realtime (braucht vLLM/CUDA).
- Kursmaterial am Mini-PC und im Scratchpad gelöscht.

## 2026-11-27 20:05– – Zweite Messrunde Mini-PC (Claude, Auftrag „Alles wird getestet … keine Entscheidung bevor wir nicht alle Zahlen zusammen haben“)
- Kursvideos für die Messung erneut auf den Mini-PC kopiert (werden nach der Runde gelöscht). Nur Zahlen, keine Inhalte.
- Nemotron Transcribe mit Whisper-Sprachgruppen: Meeting 13,3 % (Deutsch 21,6 %, Englisch 11,0 %); Fenster 0–5 min weiterhin übersetzt.
- Qwen3-ASR-1.7B mit Sprachgruppen: Meeting 12,9 %. Qwen3-ASR-0.6B CPU: Kurs 8,7 %.
- primeline whisper-large-v3-turbo-german (eigene Umwandlung BF16→f32→ggml): Kurs 11,1 %, Meeting 11,2 % (Deutsch 11,5 %, Englisch 8,8 %).
- Canary-180m-flash (sherpa-onnx): Kurs 11,3 %, Meeting mit Sprachgruppen 18,0 % (Deutsch 27,9 %), 538 s.
- Voxtral Mini 4B Realtime (llama-mtmd-cli, Vulkan): Kurs 7,6 % (nach Filtern der Statuszeilen, Test rot→grün), Meeting mit 60-s-Stücken 11,7 % (Deutsch 8,5 %, Englisch 10,0 %), 3.829 s (Modell wird je Stück neu geladen). 300-s-Stücke schneiden ab (75,7 %).
- Gemma 4 E4B (ggml-org GGUF Q8_0, SHA256 ok): llama-mtmd-cli stürzt bei Audio ab (0xC0000409, auch auf CPU); über llama-server (Vulkan) läuft es → neuer Prüfmotor `llama` (Ton + Anweisung, Test rot→grün). Kurs 14,2 % (Clips 4–23 %, mehr ersetzte und fehlende Wörter), Meeting 33,5 % (Deutsch 32,5 %, Englisch 39,7 %), schnell: Meeting 474 s.
- Diktat-Antwortzeit am Mini-PC (Kursclip 5/10/20 s, zweiter Durchgang, Modell geladen): Whisper turbo GPU 0,55/0,60/0,68 s; Qwen3-ASR-0.6B CPU 0,36/0,84/1,79 s; Gemma 4 GPU 0,45/1,03/2,11 s; Qwen3-ASR-1.7B CPU 0,91/2,06/4,02 s; Parakeet nur Rechnen 0,16/0,28/0,53 s (Aufruf mit Laden 2,9–3,4 s); Canary-180m nur Rechnen 0,34/0,60/1,40 s (mit Laden 1,5–2,6 s).
- Nur mit Laden je Aufruf messbar: Nemotron Streaming 1,1/1,5/2,2 s, Nemotron Transcribe 7,1/8,8/9,5 s (`nemo-speech serve` stürzt mit GGML_ASSERT ne1 == ne11 ab, kein Schalter gegen Stapelbetrieb), Voxtral Realtime 38/40/44 s (llama-server: Vulkan stürzt ab, CPU meldet HTTP 501; residente Messung nicht möglich).
- Nicht getestet: Cohere Transcribe (gesperrtes Modell, wartet auf Claus' Hugging-Face-Anmeldung am Mini-PC).
- Kursmaterial am Mini-PC (eingang\kurs, ausgabe\kurs-*) und im Scratchpad gelöscht (Prüfung: 0 Dateien übrig).

## 2026-11-28 – Whisper turbo als Dienst am Mini-PC (Claude, Auftrag „Dann lass uns whisper turbo einbauen und das Thema beenden“; Diktat-Weg „Über den Mini-PC“)
- Entscheidung in E-033/E-034 festgehalten, Modellvergleich beendet (Commit d12f125).
- Mini-PC: Aufgabe `VoiceAffAIrs-Whisper` (bei Anmeldung, startet nach Absturz neu) mit `C:\MiniPC-Tools\voiceaffairs-dienst\whisper-start.ps1`: ggml-large-v3-turbo.bin (unkomprimiert), 127.0.0.1:8178, `-l auto -mc 0`, Pfad `/v1/audio/transcriptions` (OpenAI-kompatibel wie in der App erwartet).
- Erreichbar nur über `tailscale serve` (tailnet only, kein Funnel): https://desktop-l99h3an.tail74f2e6.ts.net:8445/v1. Bestehende Freigaben (8095, 8444) unverändert.
- Control: lauscht nur auf 127.0.0.1:8178. Misuse: LAN 192.168.178.132:8178, Tailscale-IP:8178 und LAN:8445 vom Mac aus abgelehnt (Zeitüberschreitung). State: Anfrage in App-Form (model, verbose_json, language=de) vom Mac über das Tailnet HTTP 200, 10 s Ton in 0,71–0,76 s, Segmente mit start/end/text wie von `RemoteSpeechEngine.segments` erwartet.
- Befund App-Weg für Mitschnitte: Die App nutzt eine Einstellung (`asrEngine`) für Diktat und Dateien. Meeting über diesen Weg (600-s-Fenster, Sprache automatisch) 25,9 % (Deutsch 12,3 %, Englisch 22,3 %, Englischanteil 79 %) gegen Mac lokal 9,0 % – Whisper erkennt die Sprache nur einmal je Fenster. Kein weiterer Abstimmungslauf.

## 2026-11-28 – Testmodelle am Mini-PC gelöscht (Auftrag Claus: „Alles was wir nicht mehr brauchen muss wieder gelöscht werden“)
- Gelöscht (alle am 27.11. für A-033 angelegt): models\canary-1b-v2, gemma4, nemotron, qwen3-asr-0.6b, qwen3-asr-1.7b, qwen3-asr-gguf, voxtral, voxtral-rt, ggml-large-v3.bin, ggml-primeline-turbo-de.bin; stt\canary180; nemo-speech-0.3.0; llama.cpp-b12816; voiceaffairs-qs\venv-qwen, venv-canary. 58,8 GB frei geworden (jetzt 922 GB frei).
- Behalten, weil anders genutzt: ggml-large-v3-turbo.bin (Diktatdienst), ggml-large-v3-turbo-q5_0.bin (Juno-STT, va_worker-Standard), ggml-base.bin (Shout/compute-runner), ggml-small.bin (Herkunft 25.11. unklar), stt\parakeet (Mini-PC-Agent A-052), C:\MiniPC-Tools\qwen (Juno-TTS), Ollama-Modelle, eingang\ Meeting-Aufnahmen (für die offene handkorrigierte Referenz).
- Nachweis: Dienst VoiceAffAIrs-Whisper läuft weiter, 127.0.0.1:8178 antwortet 200.
- Offen: va_worker.py enthält noch die Motoren der verworfenen Modelle (Pfade jetzt ins Leere).

## 2026-11-28 abends – Vorschaltdienst am Mini-PC: Diktat und Mitschnitte über einen Endpunkt (Auftrag Claus: „Erst Mal alles 100% am Mini“)
- `server/va_proxy.py` (TDD: test_va_proxy 11 Tests rot 9 Fehlschläge/2 Fehler → grün; gesamt 47/47) vor zwei whisper-server-Instanzen (turbo, -mc 0): 8178 Diktat, 8179 Mitschnitt. Weg: ≤ 60 s oder feste Sprache direkt, sonst Variante F je Fenster.
- `server/dienst-start.ps1` ersetzt whisper-start.ps1 in der Aufgabe VoiceAffAIrs-Whisper; tailscale serve :8445 → 127.0.0.1:8180.
- Meeting über App-Weg (600-s-Fenster, Sprache automatisch): 11,3 % (vorher 25,9 %), 208 s für 64 min, 30–33 s je Fenster.
- Diktat vom Mac über tailnet: 0,49/0,57/0,75 s; parallel zu Mitschnitt-Fenster 1,27/0,93/1,16 s.
- Missbrauch: LAN- und Tailscale-IP auf 8179/8180, LAN auf 8445 → keine Verbindung; /inference 404; kein WAV 400; 70 MB 413.
- Offen: Sprechertrennung und Zusammenfassung noch am Mac (Schritt 16); Diktat-Abnahme Claus ab Montag.

## 2026-11-28 spät – Android-App mit Bubble (A-007, Auftrag Claus: „Bubble mit dem Icon … umschalten zwischen Diktat und Meeting. Mehr braucht es nicht.“)
- Werkzeug: Temurin 17.0.21.1 (Adoptium-API, SHA256 ok) und Gradle 8.7 (services.gradle.org, SHA256 ok) im Benutzerordner `~/Library/Java`, ohne Admin; Wrapper mit `distributionSha256Sum`. AGP 8.5.2 laut offizieller Tabelle für API 34/JDK 17/Gradle 8.7.
- `android/`: Bedienungshilfe-Dienst (Bubble an editierbaren Feldern, nicht an Passwortfeldern), Vordergrunddienst Mikrofon, Einfügen per ACTION_SET_TEXT am Cursor, sonst Einfügen aus Zwischenablage; Meeting in 600-s-Fenstern ohne Sprache, Transkript in der App, nicht übertragene Aufnahmen erneut senden.
- TDD: CoreTest 18 Tests, rot 15 Fehlschläge → grün 18/18. Lint 0 Fehler, 7 Hinweise (5 × SetTextI18n, InlinedApi POST_NOTIFICATIONS, DataExtractionRules-Hinweis trotz allowBackup=false + Regeln). APK release (Debug-Schlüssel), apksigner ok, sha256 468170b41d26fd63137521095d74bd0358a07bf518c67eb8cf1048d264e79e10. Rechte: RECORD_AUDIO, INTERNET, FOREGROUND_SERVICE(_MICROPHONE), POST_NOTIFICATIONS; Bubble-Dienst nur mit BIND_ACCESSIBILITY_SERVICE erreichbar, RecordService nicht exportiert, kein Klartext-Verkehr.
- Offen: Abnahme am Galaxy Z Fold 8 (Mikrofon aus dem Hintergrund, Einfügen in WhatsApp/Gmail/Chrome/Samsung Notes, Meeting über Akku-Sperre hinweg).

## 2026-11-30 – Mac-App aus Stand 822f349 installiert (Claude)
- Auftrag Claus: „dann bitte die auf allen geräten installieren“. Bedingung erfüllt: neben „Meeting 2026-11-27 11-09.m4a“ liegt die .json, keine Aufnahme offen.
- Das v3-Archiv vom 27.11. 11:13 fehlten A-027, A-029 und A-030. Deshalb frischer Release-Build aus 822f349 (Developer ID, Hardened Runtime): BUILD SUCCEEDED, codesign verify ok, get-task-allow 0, kein SUFeedURL, Bundle-ID com.kiaffairs.voiceaffairs, rebrand --check OK (pruefung/v4-gates.log).
- Alte App gesichert unter pruefung/backup-v1/ (Rückweg: App beenden, zurückkopieren). Neue App unter /Applications installiert, Signatur dort verifiziert, gestartet.
- Live damit am Mac: A-016 (Pausenkorrektur), A-018, A-020, A-021, A-022, A-024 bis A-027, A-029, A-030. Abnahme am Gerät durch Claus offen.
- Mini-PC (Windows): seit dem Build vom 26.11. (6550330) keine Änderung unter windows/, keine Neuinstallation nötig.
- Android: kein Gerät per adb verbunden, APK (sha256 468170b4…) nicht installiert.

## 2026-11-30 – A-035 Pille klappt beim Überfahren auf (Claude)
- Auftrag Claus: Pille beim Überfahren verbreitern, drei Symbole, ohne Klick wieder zuklappen. Security S0 (nur lokale Oberfläche, keine neue Grenze).
- Rot: 7 neue Tests in PillActionsTests, Kompilierfehler „cannot find 'PillHover'“. Grün: 11/11. Volle Suite 988/0 (1 übersprungen).
- Release-Build installiert und gestartet; Signatur ok, get-task-allow 0, rebrand --check OK.
- Befund Endpunkt: „Eigener Endpunkt“ steht nicht direkt unter Modelle, sondern unter Transkription → Verarbeitung „Anbieter“ → Anbieter-Liste. Die Vorlage verlangt einen Schlüssel, der Dienst am Mini-PC prüft keinen; ein Platzhalter genügt.

## 2026-11-30 – Bestätigung Zielbild A-033 (Claus)
- Claus 30.11.2026: „für später bleibt die aussage stehen. ALLES auf dem MiniPC.“ Gilt auch für Aufbereitung und Zusammenfassung (Plan-Schritt 16). Für den Kursvergleich bleibt die Aufbereitung vorübergehend am Mac, weil der Dienst am Mini-PC bisher nur `/v1/audio/transcriptions` anbietet.
- Kursvergleich (A-017): Claus spielt ein eigenes Video (30 min Original, 1,5-fach) ab; Wispr und VoiceAffAIrs (Transkription über den Mini-PC) nehmen gleichzeitig auf.

## 2026-11-30 10:05–10:34 – A-017 Dreifachvergleich Original / Wispr / VoiceAffAIrs (Claus, Claude)
- Claus spielte ein Kursmodul „Second Brain“ (ca. 36 min, 1,5-fach) ab; Wispr und VoiceAffAIrs (Notetaker, Transkription über den Mini-PC, `asrEngine = remote`) nahmen gleichzeitig auf, Mikrofon auf 0. VoiceAffAIrs: 1.450 s Ton, Erkennung 104 s, Sprecher 6 s, Zusammenfassung 195 s (am Mac), gesamt 305 s.
- Referenz: fünf Auszüge des Plattform-Transkripts, die Claus eingefügt hat (410 Wörter). Ergebnis gegen das Original: Wispr 9,5 %, VoiceAffAIrs 9,8 %. Je Stück: 6,5/3,2 · 4,8/6,5 · 21,8/12,7 · 11,8/7,9 · 7,1/13,5 % (Wispr/VA). Abstand Wispr ↔ VA gesamt 9,4 %.
- Befund: Der bisherige Abstand von rund 10 % heißt nicht „VA 10 % schlechter“; gegen das Original liegen beide gleichauf (Stichprobe klein).
- Fehlerarten: VA schreibt „Cloud“ statt „Claude“ (58× Cloud, 7× Claude; Wispr 68× Claude). Wispr schreibt „ND-Dateien“ statt „MD-Dateien“ (9×). Das Plattform-Transkript ist geglättet (Füllwörter fehlen) und enthält selbst „Cloud Co.“; es belohnt dadurch VAs Cloud-Fehler.
- Skript und Referenz: pruefung/kurs-vergleich-2/ (lokal, ignoriert). Offen: vollständige Plattform-Transkripte als Dateien für eine Messung über alle rund 5.000 Wörter.
