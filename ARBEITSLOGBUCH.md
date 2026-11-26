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
