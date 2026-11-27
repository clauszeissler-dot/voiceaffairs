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

## L-004 – Abtastrate am echten Gerät messen
- Datum / Quelle: 26.11.2026, A-016. Status: bestätigt.
- Beobachtung: 945 grüne Tests, aber jeder Headset-Mitschnitt war defekt; kein Test verglich Dateidauer mit der Uhr am Gerät. Dem Nutzer war die Aufnahme als testbereit gemeldet worden, ohne Probeaufnahme.
- Konsequenz: Änderungen am Aufnahmeweg mit SystemAudioDeviceTests (AUDIO_GERAET) belegen; „testbereit“ nur mit gemessener Probeaufnahme melden.
- Prüfpunkt: nächste Änderung am Aufnahmeweg.

## L-005 – Prüfungen selbst ausführbar machen, bevor ein Nutzerklick verlangt wird
- Datum / Quelle: 26.11.2026, A-017. Status: bestätigt.
- Beobachtung: Der Test wartete 3 Stunden auf fünf Klicks; ein Testprogramm aus den App-Quellen lief danach in wenigen Minuten ohne Klick.
- Konsequenz: Zuerst einen Weg ohne Nutzeraktion prüfen (Quellen direkt ausführen), erst dann um Klicks bitten.
- Prüfpunkt: nächste Abnahme, die eine Aktion in der App braucht.

## L-006 – Angekündigte Testkandidaten vollständig abarbeiten oder als offen benennen
- Quelle: Claus 27.11.2026 („Ich sehe hier jetzt nicht den Test von Mistral, was oben noch mit angegeben war“).
- Geltung: Modell- und Variantenvergleiche (A-033, QS-Schleife).
- Status: aktiv.
- Konsequenz: Jeder vorher genannte Kandidat steht im Ergebnisbericht mit Messwert oder ausdrücklich als „nicht getestet, Grund“. Kein Bericht, der nur die getesteten Kandidaten aufführt.
- Prüfpunkt: Vor dem Ergebnisbericht die angekündigte Kandidatenliste Zeile für Zeile gegen die Tabelle abgleichen.
