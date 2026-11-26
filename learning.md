# Learnings: VoiceAffAIrs

Owner: Claus Zeißler · Geltungsbereich: Fork-Pflege VoiceAffAIrs

Status: `beobachtet`, `kandidat`, `bestätigt/aktiv`, `ersetzt`.

| ID | Datum / Quelle | Beobachtung | Status | Konsequenz | Prüfpunkt |
| --- | --- | --- | --- | --- | --- |
| L-001 | 26.11.2026 Umbranding | Ein Fork übernimmt mit dem Appcast auch den Update-Kanal des Originals | beobachtet | Update-Quellen bei jedem Upstream-Merge prüfen (`tools/rebrand.py --check`) | nach nächstem Merge |

## L-002 – Gleitkomma-Geometrie mit Toleranz prüfen
- Datum / Quelle: 26.11.2026, A-012-Testlauf. Status: beobachtet.
- Beobachtung: Relative Bildschirmkoordinaten ergaben nach Umrechnung 830.0000000000001 statt 830; exakter CGPoint-Vergleich erzeugte einen falschen Fehler.
- Konsequenz im Test: x/y einzeln mit Genauigkeit 0,0001 vergleichen. Zuständige Regel: TDD und fachlich passende Assertions.
- Prüfpunkt: Geometrietest bei A-012 grün; Übertragbarkeit auf nächste Geometrieänderung offen.

## L-003 – Hintergrundlauf von `codex exec` nachweisen
- Datum / Quelle: 26.11.2026, A-012. Status: bestätigt.
- Beobachtung: `codex exec` ohne `< /dev/null` wartete 80 Minuten auf Eingabe, dem Nutzer wurde „baut“ gemeldet.
- Konsequenz: Standardeingabe schließen und kurz nach dem Start prüfen, dass das Log eine Sitzung zeigt, bevor „läuft“ gemeldet wird.
- Prüfpunkt: nächster Codex-Auftrag.

