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
