# Prüfbericht CRA-Dokumentation: VoiceAffAIrs unversioniert

Generiert von cra-dokumentation 1.0.0. Stand der SBOM: 2026-11-26T06:05:18Z. Diese Datei wird automatisch überschrieben.

**Gesamtstatus:** 🟢 grün

## SBOM (BSI TR-03183-2 v2.1.0)

- Format: CycloneDX 1.7 (JSON) ✅
- Komponenten: 1
- Ersteller (Pflichtfeld): KI AffAIrs, info@affairs-consulting.de, https://affairs-consulting.de ✅
- Keine Schwachstellendaten in der SBOM (BSI §3.1) ✅

- Alle Pflichtfelder je Komponente gefüllt ✅

## CBOM (Kryptografie)

| Verfahren | Bewertung | Fundstellen |
| --- | --- | --- |
| CSPRNG | ℹ️ Zufall | android/app/src/main/java/de/kiaffairs/voiceaffairs/Platform.kt:88 |

Ohne Standard-OID (keine erfunden; cdx-validate meldet das als Hinweis): CSPRNG.

Methode: statische Mustererkennung. Kein Beweis für Vollständigkeit; dynamisch gewählte Verfahren werden nicht erkannt.

## Lebenszyklus (OWASP CLE 1.0 / ECMA-428)

- [OFFEN] Noch kein Release (Git-Tag wie v1.0.0) und kein Übergabedatum. Die CLE-Datei entsteht beim ersten Tag bzw. mit der Übergabe.

## Nicht automatisch abgedeckt

- Schwachstellenbehandlung und Meldeprozess (CRA Art. 14, seit 11.09.2026): siehe `BSI-CRA/CRA-Checkliste.md`.
- DSGVO-Angaben: siehe `DSGVO/README.md`.
