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
- Nachtrag 28.11.2026: Wiederaufgenommen (Claus, Chat). Lösung: eigene schlanke Android-App (Kotlin, Views, keine Fremdbibliotheken) mit Bedienungshilfe-Dienst wie Wispr Flow: Bubble beim Fokus auf ein editierbares Feld, Antippen startet Diktat, Text wird ins Feld eingefügt; Lang-Drücken schaltet auf Meeting. Erkennung über den Mini-PC-Endpunkt (E-034). Verworfen: eigene Tastatur (Claus: „brauche ich nicht“), Webseite (kein Diktat in anderen Apps), Portierung von shout (iOS/Swift nicht übertragbar). Live seit: noch nicht live. Offen: Abnahme am Galaxy Z Fold 8.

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

## E-012 (A-012)
- Problem: Diktat, Meeting-Mitschnitt und Scratchpad sollen ohne Wechsel ins Hauptfenster erreichbar sein.
- Lösung: Die vorhandene RecordingIndicator-Pille öffnet drei Aktionen mit den aktuellen Kürzeln. Diktieren nutzt `startRecording`, Notetaker denselben `MeetingRecorder` und `finishMeetingRecording` samt Warteschlange, Scratchpad den vorhandenen PanelController. Notetaker-Kürzel: ⌃⌥M; bei belegter Taste „Keine“. Bestehende Kürzel werden beim Start nicht verdrängt. Recorder-Zustand steuert Start-/Stopptext und orange Pillenanzeige. Nicht aktivierendes Panel, `canBecomeKey/Main = false`; Scratchpad öffnet ohne Fokusübernahme. Standard: Pille an, rechts mittig; gespeicherte Einstellungen und die bestehende relative Positionspersistenz bleiben erhalten. Ausschalten über „Pille immer anzeigen“ blendet die dauerhafte Aktionspille aus; die bisherigen Hinweise während eines Diktats bleiben erhalten.
- Verworfen: zweite Recording-Pipeline, zweites Scratchpad, neue Farbwerte, Windows-Port. Lucide-Originale aus der zentralen Sammlung: play, book-open, section als dort verfügbare Alternativen; Originale und MIT-Lizenz lokal dokumentiert.
- Entscheidung: Claus 26.11.2026, Umsetzung Codex; Quelle: A-012-Umsetzungsauftrag in dieser Sitzung.
- Live seit: noch nicht installiert.
- Beleg: `PillActionsTests` fachlich rot, danach zusammen mit `NotesFolderTests` als isoliertes XCTest-Bundle „Executed 8 tests, with 0 failures“. Swift-Typecheck für RecordingIndicator samt Abhängigkeiten ohne Ausgabe/Exit 0, AppDelegate/SettingsView Syntaxprüfung ohne Ausgabe/Exit 0, actool erzeugt Assets.car, Rebrand-Check OK. Lokale Rohbelege in `pruefung/a012-*.log` (Git-ignoriert); Details im Arbeitslogbuch.
- Offen: vorgeschriebener Xcode-Testlauf und vollständiger Release-Build durch `sandbox-exec: sandbox_apply: Operation not permitted` vor Kompilierung blockiert. Native Sichtprüfung (drei Klickaktionen, Einfügeziel/Fokus, Notetaker Start/Stopp, Position nach Neustart, Schalter) erst nach laufendem Meeting durch Reviewer. Keine App gestartet, beendet, ersetzt oder installiert; kein Commit/Push.
- Nachtrag 26.11.2026 (Review Claude): Befund: Der Start über Pille oder ⌃⌥M zeigte weder Karte noch Ton; bei ausgeschalteter Pille wäre unbemerkt aufgenommen worden. Lösung: gemeinsame `showMeetingRecordingCard` (Startton, Karte mit Uhr/Pegel/Stopp) für erkannte und manuell gestartete Aufnahmen; Karte schließt auch beim Stoppen auf der Meeting-Seite. Kein Unit-Test möglich (AppDelegate nicht im Testziel) – Prüfung per Sicht offen. Beleg: `xcodebuild test -scheme ShoutTests` 940 Tests, 0 Fehler; Release-Build erfolgreich, Signatur ok, 0× get-task-allow.

## E-016 (A-016) Abtastrate des Systemton-Mitschnitts
- Problem: Mitschnitte über „Systemton“/„Beides“ waren zu kurz (99 s für 304 s) und ergaben Whisper-Floskeln. Messung am Gerät: Das private Aggregat taktet mit 16 kHz (Bluetooth-Headset im Gesprächsmodus), `kAudioDevicePropertyStreamFormat` meldet 48 kHz; die Umrechnung verwarf zwei Drittel.
- Lösung: Rate aus der nominalen Rate des Aggregats, Überwachung per Property-Listener, Rate je Sample-Paket an `TapResampler`, der bei Wechsel den Converter neu baut.
- Verworfen: Stream-Format; feste 48 kHz; Reparatur alter Dateien (Höhen über ca. 2,7 kHz verloren).
- Entscheidung: Claus 26.11.2026 („absolut dringend“), Umsetzung Claude. Live seit: noch nicht installiert. Beleg: SystemAudioRateTests rot→grün, volle Suite grün, Gerätetest 20,00 s bei 20,02 s Uhrzeit (16 kHz). Offen: Wechsel mitten in der Aufnahme, 48-kHz-Zustand, Probe durch Claus.
- Nachtrag 26.11.2026 15:12: Mit `kAudioAggregateDeviceTapAutoStartKey = true` liefert das Aggregat ohne Wiedergabe keine Daten (Gerätetest 0,00 s von 20 s, Messprogramm 0 Aufrufe); mit false 20,02 s von 20,01 s in Stille. Bei 44,1 kHz mit Ton 19,97/20,01 s.

- Nachtrag 26.11.2026 22:50: Live seit 26.11.2026 14:57 ist nur die Ratenkorrektur (Version 1). Die Pausenkorrektur (TapAutoStart false) steckt erst in Version 2; mit Version 1 fehlen in „Systemton“/„Beides“ voraussichtlich die Abschnitte ohne Wiedergabe. Offen: seit der Installation kein neuer Mitschnitt; der vorhandene vom 26.11. 14:40 (99,8 s, 5 Floskelzeilen) stammt aus der Zeit davor.

## E-017 (A-017) Messung des Erkennungswegs an Kursvideos (Zwischenstand)
- Problem: Nach A-016 fehlte ein Beleg zur Transkriptqualität; das Verarbeiten per Klick blieb 3 Stunden aus, die App bietet keinen Aufruf von außen.
- Lösung: Wegwerf-Testprogramm aus den App-Quellen (Stand 4c5ae52, MediaDecoder → Transcriber → LocalSpeechEngine, large-v3 turbo, Sprache de) gegen 5 Videos mit Plattform-Transkript, Netzwerk per `sandbox-exec` gesperrt, Ausgabe nur Zahlen. Abweichung vom App-Weg: Modell direkt über `modelFolder` geladen (siehe A-023), ohne Sprechertrennung, Wörterbuch, Sprachbefehle und Aufbereitung.
- Ergebnis: Abweichung 8,2 % gesamt (5,6 bis 10,8 %) von 4620 Referenzwörtern; 0 Floskeln; Dauer vollständig (letzter Abschnitt am Dateiende); längste Auslassung 4 Wörter, größte Zeitlücke 2,4 s; 27 Minuten Ton in 157 s gerechnet, Modell erstmalig in 77 s geladen. Die Referenz ist ein Plattform-Transkript, keine geprüfte Abschrift.
- Verworfen: Testziel in `project.yml` um WhisperKit erweitern; Audio an einen Anbieter geben.
- Entscheidung: Claude, 26.11.2026, Auftrag Claus („mit vorhandenen Videos und Transkripten testen“).
- Live seit: kein Produktivcode geändert.
- Beleg: Ausgabe von `tools/asr_compare.py` in dieser Sitzung; Testdateien danach gelöscht.
- Offen: Inhalt und Pegel einer echten Mitschnitt-Aufnahme (Aufnahmeweg aus A-016), Wispr-Vergleich, installierte App nicht mit diesem Lauf geprüft.

## E-018 (A-018) Aufnahme in Pille und Sidebar sichtbar
- Problem: Eine laufende Meetingaufnahme ist beim Seitenwechsel bzw. in der Pille nicht ausreichend erkennbar.
- Lösung: `MeetingWaveformView` mit einer gemeinsamen puren Höhenfunktion (`RecordingWaveform.height`), orange vertikale Balken, ruhige Bewegung bei Stille, zeitlich stehende Balken bei Pause/Bewegung reduzieren. Sidebar-Kachel zeigt Dauer und öffnet Meeting auf jeder Dashboard-Seite; Navigation scrollt bei knapper Höhe. Pille öffnet weiterhin die drei Aktionen. CombineLatest reicht Aufnahme/Pegel/Pause desselben MeetingRecorder durch; eine Meetingaufnahme hält die Pille auch ohne Dauerpillen-Einstellung sichtbar.
- Verworfen: zweiter Recorder, zweite Pegelberechnung, eigener Aufnahmetimer; Änderungen am Audioweg.
- Entscheidung: Claus, 26.11.2026, konkreter Umsetzungsauftrag; Umsetzung Codex.
- Live seit: nicht installiert, ausschließlich Arbeitsbaum.
- Beleg: `/tmp/voiceaffairs-ui-tests/red.log` (4 Tests, 6 erwartete fachliche Fehler gegen Minimalbaseline), `final-logic.log` (nach Dauer-Test 5/0); `wave-typecheck.log`; Syntaxprüfung. Native Abnahme offen.
- Offen: Reviewer prüft Pille/Menu, Pause, Stille, Reduce Motion und Sidebar auf allen Seiten an der laufenden App nach eigenem Build.

## E-020 (A-020) Startseite
- Problem: Statistik und letzte kopierbare Diktate sind erst nach Navigation erreichbar.
- Lösung: erster und voreingestellter Tab „Start“; Wörter gesamt, durchschnittliche Wörter pro Minute und aktuelle Tagesserie direkt aus StatsStore (keine neue Statistikrechnung). Letzte 20 Diktate aus DictationHistory, absteigend nach Zeitpunkt, gruppiert Heute/Gestern/Datum, mit Uhrzeit und ungekürztem Text über die Inhaltsbreite. Kopierknopf je Eintrag bestätigt für 1,5 Sekunden; ältere Bestätigung wird bei erneutem Klick abgebrochen. Leerzustand, deutsche Loc.t-Texte und englische Einträge; bestehende Verlauf-/Statistikseiten bleiben.
- Verworfen: paralleler History-/Statistikstore, Kürzen langer Diktate, automatische Zwischenablageänderung.
- Entscheidung: Claus, 26.11.2026, konkreter Umsetzungsauftrag; Umsetzung Codex.
- Live seit: nicht installiert, ausschließlich Arbeitsbaum.
- Beleg: pure Gruppierung und Dauerformatter isoliert rot→grün, 5/0 XCTest; StartView-Syntaxprüfung. Exakter View-Typecheck wegen SwiftUI.State-Makroprozess sandboxblockiert; zusätzliche Diagnosekopie mit explizitem State-Speicher typgeprüft (kein Ersatz für Originalbuild).
- Offen: Reviewer prüft Fensterbreiten, volle Texte, Kopieren/Bestätigung und Startnavigation nativ; vollständige Suite/Build.

## E-021 (A-021 / A-008) Freigegebenes Logo und App-Symbol
- Problem: Die Wortmarke bricht in der Sidebar um; App-Symbol stammt vom Original.
- Lösung: Quelle ist das freigegebene Original `/Users/kiaffairs/Movies/kiaffairs_Designkit/assets/Logos/ki-affairs-logo-verlauf.png`, 483×502 px, README daneben gelesen. Byteidentisch als `BrandLogo` eingebunden. Dashboard, About und Onboarding verwenden das Logo aspect-fit, 64 pt breit, ohne Neufärbung/Beschnitt/Verzerrung/Schatten; Produktname einzeilig mit lineLimit/fixedSize. Im Onboarding/About horizontale Anordnung zur Begrenzung der Höhe.
- App-Symbol: `tools/make_brand_icon.py` (Pillow) erzeugt aus dem lokalen Original einen 1024px-Master: dunkle #1A1A1A-Platte 824×824 px, Radius 184 px, transparenter Rand 100 px, Logo zentriert in nativen 483×502 px ohne Hochskalierung. Alle sieben vorhandenen PNG-Größen aus Contents.json generiert; Quellbild bleibt unverändert. Reproduktion: `python3 tools/make_brand_icon.py`.
- Verworfen: synthetische Wortmarke, Logo-Retusche, Hochskalieren, Änderung des Menüleisten-Symbols.
- Entscheidung: Logo-Freigabe Claus 26.11.2026 und konkreter Auftrag dieser Sitzung; Menüleisten-Symbol bleibt ausdrücklich bis Nutzerentscheidung unverändert. Umsetzung Codex.
- Live seit: nicht installiert, ausschließlich Arbeitsbaum.
- Beleg: `tools/test_brand_icon.py` rot (fehlende Platte)→grün; Quellhash und Bildgeometrie geprüft; Master mit lokalem Bildwerkzeug angesehen. Keine App gestartet.
- Offen: native Icon-/Layoutabnahme durch Reviewer; Menüleisten-Symbol gesondert entscheiden.

## E-022 (A-022) Überschaubare Modellauswahl
- Problem: Der vollständige Katalog überlädt die Modelle-Seite.
- Lösung: pure `ModelVisibility.filter` behält ausgewählte, lokal vorhandene und für RAM empfohlene Modelle in Katalogreihenfolge. Gilt für ASR, Textkatalog und live entdeckte Textmodelle; gescannte lokale Modelle bleiben sichtbar, soweit vorhanden oder ausgewählt (veraltete Funde nur mit Alle-Schalter). Textmodell-Status kommt aus ModelStore; ASR wird am bestehenden WhisperKit-Cachepfad (ausdrücklich gewählter Basisordner bzw. Documents/huggingface) anhand vorhandener CoreML-Komponenten erkannt. „Alle Modelle anzeigen“ ist standardmäßig aus und über AppStorage/showAllModels gespeichert.
- Verworfen: Modelle löschen, Auswahl ändern, neuen Modell-Ladeweg bauen, MLX-Cache fälschlich als WhisperKit-Standard verwenden.
- Entscheidung: Claus, 26.11.2026, konkreter Umsetzungsauftrag; Umsetzung Codex.
- Live seit: nicht installiert, ausschließlich Arbeitsbaum.
- Beleg: Filtertest rot (unpassende Modelle sichtbar)→grün, gesamter isolierter Swift-Lauf 5/0; Syntaxprüfung. Exakter ModelsView-Typecheck durch SwiftUI.State-Makroprozess sandboxblockiert.
- Offen: Reviewer-Build/volle Suite und native Prüfung von Auswahl, Cacheerkennung, Filterumschaltung und Persistenz nach erneutem Öffnen.

## E-026 (A-026) Keine hängende Klang-Engine nach dem Mitschnitt-Stopp
- Problem: Nach dem Stopp um 09:53:10 am 27.11.2026 lief die SoundCues-Engine 4 min in einer Fehlerschleife (TooManyFramesToProcess 882 > 512, rund 11.700 Meldungen) und hielt das Headset belegt. Den Stopp-Ton hat Claus nicht gehört (bestätigt 27.11.2026).
- Lösung: (1) `MeetingRecorder.teardown()` fasst `engine.inputNode` nur noch an, wenn die Quelle `.microphone` war (`releasesEngineInput(for:)`). Bei „Systemton“ und „Beides“ wird keine Audio-Einheit am Standard-Eingang mehr angelegt, also gibt es keinen Gerätewechsel. (2) SoundCues beobachtet `AVAudioEngineConfigurationChange` und verbindet vor dem nächsten Ton neu (`SoundCueEngineState`). (3) Zeitlimit: Die Engine wird spätestens nach Tonlänge + 1 s pausiert, auch wenn der Abspiel-Rückruf ausbleibt.
- Verworfen: Engine nach jedem Ton komplett neu anlegen (kostet Startlatenz bei jedem Diktat); Fehlermeldungen nur unterdrücken.
- Entscheidung: Claus, 27.11.2026 („dann mach die änderungen“); Umsetzung Claude.
- Live seit: nicht installiert, ausschließlich Arbeitsbaum.
- Beleg: AudioStopCleanupTests rot (7 Assertion-Fehler, pruefung/a026-red.log) → grün 12/12 mit MeetingMicrophoneTests (pruefung/a026-green.log); App-Build erfolgreich (pruefung/a026-build.log).
- Offen: Gerätenachweis nach Installation: Mitschnitt „Beides“ mit Bluetooth-Headset stoppen, Stopp-Ton hörbar, `log show` ohne TooManyFramesToProcess. Ob (2) allein die Puffergröße korrigiert, ist ohne Gerät unbelegt; (1) und (3) begrenzen den Fehler in jedem Fall.

## E-024 (A-024) Notetaker ohne Karte, Aufnahme in der Pille
- Problem: Beim Start über die Pille oder ⌃⌥M erschien die schwebende Karte „Meeting wird mitgeschnitten“. Claus will stattdessen eine kleine Animation in der Pille (27.11.2026).
- Lösung: `MeetingFeedback` unterscheidet nach Herkunft (`MeetingStartOrigin`). Notetaker: keine Aufnahme- und keine Abschlusskarte, nur der Startton. Die Pille erscheint von selbst über `setMeetingRecording`, auch wenn „Pille immer anzeigen“ aus ist, zeigt die Pegel-Animation (A-018) und stoppt über „Notetaker stoppen“ im Pillen-Menü. Erkannte Meetings behalten beide Karten, dort sind sie die einzige Anzeige mit Stopp-Knopf.
- Nachtrag zu E-012 (Review 26.11.2026: „Aufnahmekarte/Startton auch beim Start über Pille und ⌃⌥M“): Die Karte entfällt dort ab A-024 auf Wunsch von Claus. Der Startton bleibt. Dass eine Aufnahme nie unbemerkt läuft, sichert jetzt die immer eingeblendete Pille.
- Verworfen: Karte verkleinern; Zeit in der Pille (sie bleibt klein, die Zeit steht in der Seitenleiste).
- Entscheidung: Claus, 27.11.2026 („das will ich als kleine animation in der voiceaffairs pille“, „dann mach die änderungen“); Umsetzung Claude.
- Live seit: nicht installiert.
- Beleg: MeetingFeedbackTests rot (11 Fehlschläge, pruefung/a024-a025-red.log) → grün; volle Suite 963 Tests, 1 übersprungen, 0 Fehler (pruefung/a024-a026-suite.log); App-Build ok.
- Offen: native Abnahme durch Claus: Start über Pille und ⌃⌥M ohne Karte, Pille animiert, Stopp über das Menü.

## E-025 (A-025) Transkriptionsstand sichtbar
- Problem: Nach dem Stopp war nur auf der Seite „Meeting“ zu sehen, dass transkribiert wird. Am 27.11.2026 dauerte das 8 min, den Großteil davon die lokale Zusammenfassung.
- Lösung: `MeetingProcessingStatus` fasst die Mitschnitt-Aufträge zusammen, ein laufender Auftrag geht vor einem wartenden. Texte: „Wartet auf Transkription“, „Wird transkribiert · 42 %“, „Sprecher werden getrennt“, „Wird zusammengefasst · 60 %“. Die Pille bleibt bis zum Ende sichtbar und zeigt eine Teal-Welle mit dem Text als Hinweis beim Darüberfahren. Die Seitenleiste zeigt auf jeder Seite eine Kachel, ein Klick öffnet „Meeting“. Abfrage jede Sekunde.
- Verworfen: den Verarbeiten-Modus der Diktat-Pille mitbenutzen (kollidiert mit einem gleichzeitigen Diktat); Dateien-Seite mit einbeziehen (Auftrag betrifft Mitschnitte).
- Entscheidung: Claus, 27.11.2026; Umsetzung Claude.
- Live seit: nicht installiert.
- Beleg: MeetingFeedbackTests (Statuswahl, Texte, Prozentgrenzen) rot→grün; volle Suite 963/0; App-Build ok.
- Offen: native Abnahme durch Claus: Welle in der Pille und Kachel in der Seitenleiste während eines echten Laufs. Die Englisch-Übersetzung der neuen Texte fehlt (Loc.t gibt dann den deutschen Text aus).

## E-027 (A-027) Zwei Tonspuren: Meeting-Ton und Mikrofon
- Problem: Claus sieht nicht, was VoiceAffAIrs vom Meeting und was von seinem Mikrofon hört (27.11.2026).
- Lösung: `SystemAudioTap.mix` misst neben der Mikrofon-Spitze jetzt auch die Spitze des Tap-Puffers (`systemPeak`). `MeetingRecorder` veröffentlicht `systemLevel` und `microphoneLevel`. Bei reiner Mikrofonaufnahme ist `systemLevel` nil. `MeetingWaveformView` zeigt bei „Beides“ drei orange Balken für den Meeting-Ton und drei cyanfarbene (#4BBCC6) für das Mikrofon, in der Pille und in der Seitenleiste. Ist nur eine Quelle aktiv, gibt es eine Welle in deren Farbe.
- Verworfen: zwei Spuren übereinander (passt nicht in die 40×26-Pille).
- Entscheidung: Claus, 27.11.2026; Umsetzung Claude.
- Live seit: nicht installiert.
- Beleg: SystemAudioMixTests ohne Umsetzung rot (Kompilierfehler `systemPeak`, pruefung/a027-red.log) → grün; volle Suite 966 Tests, 1 übersprungen, 0 Fehler (pruefung/a027-suite.log); App-Build ok.
- Offen: native Abnahme: Nur sprechen → nur Cyan bewegt sich, nur Meeting-Ton → nur Orange.

## E-030 (A-030) Zeitprotokoll je Stufe und Prüfmodus
- Problem: Ohne Zeiten je Stufe und ohne wiederholbaren Lauf lässt sich weder sagen, wo die 15:46 min für 64 min Ton hängen, noch ob eine Änderung besser oder schlechter ist (27.11.2026).
- Lösung: `FileTranscriptionQueue.process` misst Erkennung (mit Modell-Nachladen), Sprechertrennung, Zusammenfassung und gesamt (`PipelineTimings`). Die Zeiten landen in der JSON-Ablage (`timings`, optional, ältere Ablagen bleiben lesbar) und im Systemprotokoll (Kategorie „aufbereitung“, nur Zahlen). Prüfmodus `VoiceAffAIrs --qs-lauf <ausgabe> <dateien…>`: lädt beide Modelle (Ladezeiten getrennt gemessen), kopiert die Eingänge in `<ausgabe>/eingang`, damit nichts neben die Originale geschrieben wird, und nutzt dieselbe Warteschlange mit den Nutzereinstellungen. Danach schreibt er je Datei eine JSON plus `lauf.json` und beendet sich. Ausgabe in den Mitschnitt-Ordner wird abgelehnt.
- Verworfen: eigenes Kommandozeilenprogramm mit nachgebautem Ablauf (könnte von der App abweichen); Klicken in der App (nicht wiederholbar).
- Entscheidung: Claus, 27.11.2026 („log für die einzelnen schritte“, „qs loop“); Umsetzung Claude.
- Live seit: nicht installiert; Prüfmodus läuft mit dem Entwicklungs-Build.
- Beleg: QSRunTests rot (3 Fehlschläge, pruefung/a030-red.log) → grün 8/8; volle Suite 974 Tests, 1 übersprungen, 0 Fehler (pruefung/a030-suite.log); App-Build ok.
- Offen: Laden ohne Netz (A-023 kann den Erkennungs-Rückfall betreffen); erster echter Lauf.

## E-029 (A-029) Mitschnitte in Originalsprache, Zusammenfassung auf Deutsch
- Problem: Mitschnitte nutzten die feste Diktier-Sprache „de“. Englische Passagen wurden ins Deutsche übersetzt: im Meeting vom 27.11. 60–64 min nur 23 % Englisch statt 96 %, 30,6 % Abweichung in englischen Abschnitten.
- Lösung: Eigene Einstellung `fileTranscriptionLanguage` für Mitschnitte und Dateien (`FileLanguagePolicy`). Standard ist die Originalsprache: Whisper erkennt die Sprache je 30-s-Fenster selbst. „dictation“ übernimmt die Diktier-Sprache, ein Sprachcode setzt sie fest. Das Diktat bleibt unverändert. Die Zusammenfassung bleibt auf Deutsch (Vorgabe Claus 27.11.2026, Prompt unverändert).
- Verworfen: die Diktier-Sprache auf „automatisch“ stellen (würde das Diktat verändern); Sprache nur einmal je 120-s-Block erkennen (gemischte Blöcke).
- Entscheidung: Claus, 27.11.2026 („transkript soll in der original sprache erhalten bleiben … zusammenfassung dann rein auf deutsch“); Umsetzung Claude.
- Live seit: nicht installiert.
- Beleg: FileLanguageTests rot (Typ fehlt) → grün; Suite 978/0. QS Lauf 1 (fest de) → Lauf 2 (Originalsprache), Meeting gegen Wispr: gesamt 25,2 → 9,0 %, Englisch 30,6 → 9,8 %, Deutsch 11,0 → 9,3 %, 40–45 min 18,6 → 13,3 %, 0–10 min unverändert 7,5/7,3 %. Englischanteil der App in englischen Abschnitten 73 → 92 %. Abschnitt 60–64 min 100,5 → 11,2 %. Probe 4:23: 0,3 % Abweichung zum Vorlauf.
- Offen: native Einstellung in der Oberfläche (aktuell nur Standard und Startargument); Bestätigung in Lauf 3 und 4 (Wiederholbarkeit).
- Nachtrag 27.11.2026 (E-029): Meine Aussage „Zusammenfassung bleibt auf Deutsch, Prompt unverändert“ war zu kurz gegriffen. Die Protokoll-Prompts verlangten „dieselbe Sprache wie die Eingabe“. In Lauf 2 kamen trotzdem 0 von 82 Absätzen englisch, garantiert war das aber nicht. Korrektur: `Formatter.minutesSectionPrompt` und `minutesSummaryPrompt` verlangen jetzt „Antworte immer auf Deutsch“, wörtliche Zitate und Eigennamen bleiben im Original. Das Diktat-Prompt bleibt unverändert. Beleg: MinutesLanguageTests rot (4 Fehlschläge, pruefung/a029b-red.log) → grün, Suite 981/0. Dieselben Prompts gelten für den Mini-PC-Dienst (A-033).

## E-033 (A-033) Spracherkennung für Mitschnitte am Mini-PC: Whisper large-v3-turbo
- Problem: Welches Erkennungsmodell läuft am Mini-PC für Mitschnitte (Deutsch/Englisch gemischt)? Gemessen 27./28.11.2026 an fünf Kursvideos (echte Referenz, 4.620 Wörter) und am Meeting vom 27.11. (64,5 min, Abstand zu Wispr, keine echte Fehlerrate).
- Lösung: Whisper large-v3-turbo unkomprimiert am Mini-PC (Vulkan), Ablauf Variante F: Stücke nur zur Spracherkennung, dann Abschnitte gleicher Sprache am Stück mit `-mc 0`. Kurs 9,5 %, Meeting 10,7 % (Deutsch 11,8 %, Englisch 9,5 %), Erkennung ca. 276 s.
- Bewusst in Kauf genommen: Mac-WhisperKit ist genauer (Kurs 8,2 %, Meeting 9,0 %); der Mini-PC-Weg tauscht ca. 1–1,7 Punkte gegen Leerlauf am Mac (A-033).
- Verworfen (Kurs / Meeting gesamt):
  - Qwen3-ASR-1.7B 7,1 % / 12,2 % (Deutsch im Meeting 13,9 %), nur CPU, Meeting 1.451 s; Voxtral Realtime 4B 7,6 % / 11,7 % (Deutsch 8,5 %), 3.829 s, kein residenter Betrieb am Mini-PC möglich.
  - Nemotron Transcribe 30B 7,4–9,5 % / 13,3–24,9 % (übersetzt gemischte Abschnitte); primeline turbo-de 11,1 % / 11,2 %; Canary-1b 10,1 % / 13,5 %; Canary-180m 11,3 % / 18,0 %.
  - Parakeet 9,1 % / 19,7 %; Nemotron Streaming 12,3 % / 19,1 %; Gemma 4 E4B 14,2 % / 33,5 %; Voxtral 3B 38,6 %; Whisper large-v3 – / 11,5 %; Beam 5 (GPU-Absturz, CPU zehnfach langsamer).
  - Nicht getestet: Cohere Transcribe (gesperrtes Modell; laut Hersteller- und Presseangaben schwächer bei Deutsch, keine eigene Spracherkennung) – auf Wunsch von Claus nicht weiterverfolgt.
- Entscheidung: Claus, 28.11.2026 („Dann lass uns whisper turbo einbauen und das Thema beenden“); Messung Claude.
- Live seit: nicht eingerichtet.
- Beleg: ARBEITSLOGBUCH 27.11.2026 (Varianten A–F, zwei Modellrunden), Commits 46be0bc, 642d521, 201d3bb, a405564.
- Offen: Dienst am Mini-PC (Plan Schritt 16) mit genau dieser Einstellung; Abgleich über den echten App-Weg; handkorrigierte 10-min-Referenz von Claus.

## E-034 (A-034) Diktat: Modell Whisper large-v3-turbo, Weg noch offen
- Problem: Diktat muss schneller sein als Mitschnitte.
- Lösung: Modell Whisper large-v3-turbo. Antwortzeit am Mini-PC bei geladenem Modell 0,27/0,35/0,48 s (5/10/20 s, Lauf 27.11.) bzw. 0,55/0,60/0,68 s (Lauf 28.11., anderer Clip und Antwortformat); beide Läufe stehen, keiner wurde verworfen. Netz Mac → Mini-PC 1,4 ms.
- Verworfen: Qwen3-ASR-0.6B 0,36/0,84/1,79 s; Gemma 4 0,45/1,03/2,11 s; Qwen3-ASR-1.7B 0,91/2,06/4,02 s; Canary-180m und Parakeet nur mit Laden je Aufruf (1,5–3,4 s); Nemotron 1,1–9,5 s und Voxtral Realtime 38–44 s nur mit Laden messbar.
- Entscheidung: Modell Claus, 28.11.2026 (s. E-033). Weg (Mac lokal mit WhisperKit oder über den Mini-PC) entscheidet Claus.
- Live seit: –
- Offen: Antwortzeit des Mac-Wegs an denselben Proben; Wahl des Wegs.
- Nachtrag 28.11.2026 (E-034): Weg entschieden: über den Mini-PC (Claus, 28.11.2026, Auswahl „Über den Mini-PC“). Dienst eingerichtet: https://desktop-l99h3an.tail74f2e6.ts.net:8445/v1 (tailnet only), 10 s Ton in 0,71–0,76 s vom Mac. Nicht live in der App: Die Einstellung gilt auch für Mitschnitte, und die laufen über diesen Weg mit 25,9 % statt 9,0 % (Mac lokal). Offen: getrennte Einstellung für Diktat und Mitschnitte (Swift-Änderung, braucht „installieren“) oder Mitschnitte über den Dienst aus Plan-Schritt 16.
- Nachtrag 28.11.2026 abends (E-034/A-033): Claus „Erst Mal alles 100% am Mini“ – keine getrennte App-Einstellung. Stattdessen Vorschaltdienst `server/va_proxy.py` (127.0.0.1:8180, tailscale serve :8445): kurze Stücke (≤ 60 s) oder feste Sprache direkt an whisper-server 8178 (Diktat), lange Fenster ohne feste Sprache mit Variante F an eine zweite Instanz 8179 (Mitschnitt). `server/dienst-start.ps1` startet alle drei und startet Abgestürztes nach 5 s neu (Aufgabe VoiceAffAIrs-Whisper). Beleg: Meeting über den App-Weg 11,3 % (Deutsch 11,8, Englisch 9,8) statt 25,9 %, 32 s je 600-s-Fenster (App-Zeitlimit 120 s); Diktat vom Mac 0,49/0,57/0,75 s (5/10/20 s), während eines laufenden Mitschnitt-Fensters 0,93–1,27 s; LAN/IP auf 8179/8180/8445 abgelehnt, falscher Pfad 404, kein WAV 400, > 64 MB 413; Protokoll nur Weg/Dauer/Status; test_va_proxy 11/11. In der App damit ohne Codeänderung nutzbar: Einstellungen → Modelle → Eigener Endpunkt `https://desktop-l99h3an.tail74f2e6.ts.net:8445/v1`. Offen (Schritt 16): Sprechertrennung und Zusammenfassung laufen noch am Mac; Abnahme Diktat durch Claus ab 30.11.2026.

- Nachtrag 30.11.2026 (E-016, E-018, E-020, E-022, E-024 bis E-027, E-029, E-030): Live seit 30.11.2026 am Mac, Release-Build aus 822f349, installiert nach Claus' „installieren“. Beleg: pruefung/v4-gates.log. Offen: Abnahme am Gerät.

## E-035 – Pille klappt beim Überfahren auf (A-035)
- Problem: Die Pille öffnete die Aktionen nur per Klick als Textliste (310 × 158 pt). Claus 30.11.2026: beim Überfahren verbreitern, drei Symbole zeigen, ohne Klick wieder zuklappen.
- Lösung: Zustandslogik `PillHover` (PillActions.swift): Öffnen 0,12 s nach Betreten, Schließen 0,6 s nach Verlassen, Rückkehr in der Nachlaufzeit hält offen, schnelles Vorbeistreifen öffnet nicht, Aktion schließt sofort, während Diktat und Verarbeitung kein Aufklappen. Tracking im Panel per `NSTrackingArea` (`activeAlways`, weil das Panel nie Key-Fenster wird). Aufgeklappt eine Kapsel mit drei runden Symbolknöpfen (vorhandene Assets), Name und Kurzbefehl im Tooltip, senkrecht bei Seitenposition. Klick auf die Pille schaltet weiter um. Die Pille bleibt auch aufgeklappt verschiebbar.
- Verworfen: SwiftUI-`onHover`, weil es in einem nicht aktivierenden Panel nicht verlässlich meldet. Textliste beibehalten: von Claus nicht gewünscht.
- Entscheidung: Claus, 30.11.2026, Chat. Umsetzung Claude.
- Live seit: 30.11.2026 am Mac (Release-Build, installiert).
- Beleg: pruefung/a035-red.log (PillHover fehlt), a035-green.log 11/11, a035-suite.log 988/0, a035-release.log; codesign ok, get-task-allow 0, rebrand --check OK.
- Offen: Sichtprüfung durch Claus (Verzögerungen angenehm? Zuklappen wie gewünscht?). Beim Ziehen einer an einer Ecke verankerten, aufgeklappten Pille kann sie nach dem Zuklappen um einige Punkte versetzt stehen.
