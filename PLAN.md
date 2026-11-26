# Aktueller Arbeitsplan

**Sichtbares Arbeitsziel:** Claus nutzt „VoiceAffAIrs“ am Mac und am Mini-PC, ohne dass ein Update des Originals den Fork überschreibt.
**Zielort:** `/Applications/VoiceAffAIrs.app` und `C:\MiniPC-Tools\VoiceAffAIrs\app`
**Abschlussnachweis:** Info.plist- und Entitlement-Prüfung, Windows-Tests grün, beide Apps starten.

Stand: 26.11.2026

## Aktueller Umfang

- In diesem Arbeitslauf: A-002, A-003, A-004, A-005, A-009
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
| 6 | A-012, A-013 | Pille mit drei Aktionen, Notizen/Transkripte in der App | 5 | offen | Tests, Sichtprüfung Claus |
| 7 | A-014, A-015 | Live-Transkription und Transkript-Chat lokal | 6 | offen | Probe mit echtem Meeting |

## Nächster konkreter Schritt

Claus: Einrichtung am Mac (Mikrofon, Bedienungshilfen, Modell, Testdiktat). Danach A-008 Symbol nach Logo-Freigabe.
