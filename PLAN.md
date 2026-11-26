# Aktueller Arbeitsplan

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
| 9 | A-017 | Vergleich mit Wispr Flow nach Fix, Floskelfilter, ggf. zweiter Lauf | 8 | offen | Vergleichszahlen |
| 10 | A-008, A-018, A-020, A-021, A-022 | Aufnahmeanzeige, Startseite, Logo und Symbole, Modelle-Seite | 8 | offen | Tests, Sichtprüfung |
| 11 | A-019 | Live-Transkript während der Aufnahme (mit A-014) | 10 | offen | Probe mit Meeting |

## Nächster konkreter Schritt

Reviewer: Xcode-Testlauf (PillActionsTests/NotesFolderTests) und Release-Build mit funktionierenden Sandboxrechten, nice -n 10 und -jobs 4 ausführen. Nach dem laufenden Meeting native Klick-/Fokus-/Positionsprüfung; keine Installation in diesem Auftrag. Belege und Umfang: E-012 und ARBEITSLOGBUCH.md.
