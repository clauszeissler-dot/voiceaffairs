# Aktueller Auftrag A-018/A-020/A-021/A-022 (26.11.2026)

**Sichtbares Ergebnis / Zielort:** Pegelanzeige in Pille und Sidebar, Startseite mit Statistik und kopierbaren Diktaten, offizielles Logo/App-Icon, reduzierte Modellliste in diesem Arbeitsbaum.
**Abschlussnachweis:** isolierte swiftc/XCTest-Rot-Grün-Läufe unter /tmp, mögliche View-Typechecks, Rebrand-Check OK. Vollbuild und native Sicht-/Bedienprüfung beim Reviewer; keine Apps starten/beenden, kein xcodebuild, keine Installation, kein Commit/Push, kein globales Log.
**Beginn:** 2026-11-26 14:59 CET. **Letzter Zielabgleich:** 2026-11-26 15:10 CET: Umsetzung im Arbeitsbaum; Logik/Icon/Rebrand grün. Rest: Reviewer-Build/volle Suite und native Abnahme; exakte State-View-Typechecks sandboxblockiert.
**Outcome:** Claus erkennt eine Meetingaufnahme auf jeder Seite und erreicht aktuelle Diktate und passende Modelle direkt. Dauerhaftes lokales Werkzeug; Owner Claus. Ziel: alle vier UI-Anforderungen im Arbeitsbaum, native Abnahme nach Reviewer-Build.
**S0 Security Contract:** Swift/SwiftUI/AppKit; lokale vorhandene Stores, UserDefaults nur für Modellfilter. Kein neuer Aufnahmeweg, Netzwerkzugriff oder Löschweg. Verlauf bleibt Text; Kopieren nur nach Klick. Pegel werden auf endliche Werte begrenzt. Fehlende/pausierte Aufnahme erzeugt keine Aktivität. Nachweise: pure Grenzwert-/Zustandstests, Typecheck, Diffprüfung. S1 N/A: keine neue Vertrauensgrenze.

1. Erledigt — A-018/A-020/A-022: pure Verhaltenstests rot, minimale Logik grün (5/0).
2. Umgesetzt — A-018/A-020/A-022: vorhandene Recorder-/Store-Daten in UI einbinden.
3. Umgesetzt — A-021/A-008: Original-Logo und reproduzierbare App-Icons; Menüleiste bleibt offen gemäß Auftrag.
4. Erledigt — XCTest, Icon und Rebrand grün, Pille/Wellenform typgeprüft; weitere native Views nur Syntax bzw. Diagnosekopie (State-Makro blockiert). Entscheidungen/Projektlog aktualisiert.
5. Reviewer: vollständige Suite, Build, native Layout-/Animations-/Kopierprüfung (offenes Gate).

---

## Historischer Arbeitsplan A-012

**A-012 Arbeitsziel:** Drei Aktionen in der nicht aktivierenden macOS-Pille; Zielort ausschließlich dieser Arbeitsbaum. Nachweis: XCTest Rot/Grün, Release-Build, Rebrand-Check. Keine Installation, kein App-Start, kein Commit/Push, kein globales Log.
**Arbeitsbeginn:** 26.11.2026 12:49 CET. **Letzter Zielabgleich:** 26.11.2026 12:54 CET: Code und isolierte Tests fertig; Xcode-Test/Release sandboxblockiert, native Abnahme offen.
**Weg:** Verhaltenstests → bestehende Pille/Handler erweitern → Tests und Release mit nice -n 10 / -jobs 4 → lokale Belege. Native Sichtprüfung bleibt wegen laufender Aufnahme offen.
**Security Contract (S0):** Swift/SwiftUI/AppKit, lokale UserDefaults; ausschließlich bestehende Recorder-/Scratchpad-Wege. Kein neuer Daten-/Netzwerkzugriff. Invarianten: kein Aufnahmebeginn beim Öffnen des Menüs, genau ein Handler pro Aktion, keine Fokusübernahme durch Pille. Nachweise: Handler-/Zustands-/Persistenztests und Panel-Codeprüfung.
**Outcome:** Claus erreicht drei vorhandene Funktionen mit zwei Klicks ohne Fensterwechsel. Grenzen: Windows, Installation und Live-Test während der Aufnahme ausgeschlossen.

**Sichtbares Arbeitsziel:** Claus nutzt „VoiceAffAIrs“ am Mac und am Mini-PC, ohne dass ein Update des Originals den Fork überschreibt.
**Zielort:** `/Applications/VoiceAffAIrs.app` und `C:\MiniPC-Tools\VoiceAffAIrs\app`
**Abschlussnachweis:** Info.plist- und Entitlement-Prüfung, Windows-Tests grün, beide Apps starten.

Stand: 26.11.2026

## Aktueller Umfang

- In diesem Arbeitslauf: ausschließlich A-012 (macOS), umgesetzt; A-013 bleibt offen.
- Bewusst außerhalb: A-006, A-007 (Claus: zurückgestellt), A-008 (Logo-Freigabe fehlt)
- Annahme: Claus hat die Einrichtung am Mac noch nicht abgeschlossen. Mit der neuen Bundle-ID werden Mikrofon- und Bedienungshilfen-Freigabe neu abgefragt.

## Arbeitsschritte

| Schritt | Anforderungs-IDs | Konkretes Ergebnis | Abhängigkeit | Status | Prüfung |
| --- | --- | --- | --- | --- | --- |
| 0 | A-001 | Erstbau und Installation auf Mac und Mini-PC (25.11.2026) | – | umgesetzt | Mini-PC-Agent 63df61c |
| 1 | A-002, A-003 | Update-Quellen des Originals entfernt, Mac-Updater ohne Feed nicht gestartet | – | umgesetzt | Tests `tools/test_rebrand.py`, plutil am Build |
| 2 | A-004, A-005 | `tools/rebrand.py` benennt Texte und IDs um | 1 | umgesetzt | Tests, grep |
| 3 | A-009 | Mac-Release-Build ohne get-task-allow, installiert | 2 | umgesetzt | codesign |
| 4 | A-003, A-004 | Windows-Build am Mini-PC, 123+ Tests grün, installiert | 2 | umgesetzt | dotnet test |
| 5 | A-010, A-011 | Rest-Branding und KI-AffAIrs-Farben, Mac und Windows neu gebaut | 4 | umgesetzt | rebrand --check, Tests, Build |
| 6 | A-012, A-013 | Pille mit drei Aktionen, Notizen/Transkripte in der App | 5 | in Arbeit | A-012: Tests/Build; Sichtprüfung nach Meeting |
| 7 | A-014, A-015 | Live-Transkription und Transkript-Chat lokal | 6 | offen | Probe mit echtem Meeting |
| 8 | A-016 | Abtastrate des Systemton-Abgriffs korrigieren und Ratenwechsel abfangen | 6 | umgesetzt | SystemAudioRateTests, SystemAudioDeviceTests |
| 9 | A-017, A-023 | Vergleich mit Wispr Flow nach Fix, Floskelfilter, ggf. zweiter Lauf; Laden des Rückfallmodells beheben | 8 | offen | Vergleichszahlen |
| 10 | A-008, A-018, A-020, A-021, A-022 | Aufnahmeanzeige, Startseite, Logo/App-Icon, Modelle-Seite | 8 | umgesetzt | isolierte Tests grün; native Abnahme/Build offen, Menüleiste zurückgestellt |
| 11 | A-019 | Live-Transkript während der Aufnahme (mit A-014) | 10 | offen | Probe mit Meeting |
| 12 | A-024, A-025, A-026 | Notetaker ohne Karte, Aufnahme als Animation in der Pille; Transkriptionsstatus in Pille und Seitenleiste; Klang-Engine nach Stopp | 10 | umgesetzt | Tests rot→grün, Suite 963/0, Build ok; native Abnahme nach Installation |
| 13 | A-017, A-027, A-028, A-029 | Wispr-Abgleich mit Zeitversatz, zwei Pegelspuren, Laufzeit je Stufe messen und verkürzen | 12 | offen | Vergleichszahlen, Zeitmessung |
| 14 | A-030, A-032, A-029, A-031, A-028 | QS-Schleife: (1) Zeitprotokoll + Prüfprogramm, (2) Ausgangslauf mit unverändertem Code, (3) Passage 40–45 min + Englisch-Fix, (4) Bestätigungslauf, (6) Wörterbuch-Nutzen testen, (7) mind. 2 Gesamtläufe | 13 | offen | Kriterien vorab: Deutsch ≤ 8 % nicht verschlechtern, Englisch-Abschnitte ≥ 80 % Englischanteil, zweiter Lauf nur bei messbarem Gewinn |
| 15 | A-014, A-019, A-015 | Live-Transkription mit Reiter und Fragen an das Transkript, gemessen mit dem Prüfprogramm; Feinschliff am Ende nur bei belegtem Gewinn | 14 | offen | Vergleich Live gegen Dateiweg im Prüfprogramm |
| 17 | A-007 | Android-App `android/`: Bedienungshilfe-Dienst mit Bubble an Textfeldern, Diktat über den Mini-PC, Umschalten auf Meeting (Vordergrunddienst, 600-s-Fenster ohne Sprache) | 16 (Endpunkt) | in Arbeit | JVM-Tests rot→grün, Build APK; Abnahme am Fold durch Claus |
| 16 | A-033, A-034 | Architektur Mini-PC als Rechenknoten: Dienst am Mini-PC (Erkennung, Sprecher, Zusammenfassung), Mac-Client lädt Mitschnitt hoch und zeigt Ergebnis; QS-Prüfsatz am Mini-PC; Diktatweg messen | 14 | offen | QS-Lauf am Mini-PC, Mac-Last, Sicherheitsgrenze LAN/Tailscale (S1) |

## Nächster konkreter Schritt

Nach Claus' Meeting (ca. 11:00) und seinem „installieren“: Version 3 (A-024, A-025, A-026 auf Version 2) einspielen, vorher prüfen, dass neben dem Meeting-Mitschnitt die `.json` liegt (Transkript und Zusammenfassung fertig). lsof allein reicht nicht: Während der Zusammenfassung ist keine Datei offen, eine Installation würde den Auftrag abbrechen. Dann am Gerät: Notetaker über Pille starten (keine Karte, Pille animiert), stoppen (Stopp-Ton hörbar, `log show` ohne TooManyFramesToProcess), Pille und Seitenleiste zeigen den Transkriptionsstand. Danach Wispr-Vergleich (A-017), A-023, A-014 mit A-019, A-015.