# VoiceAffAIrs für Android (A-007)

Bubble an Textfeldern wie bei Wispr Flow. Die Erkennung läuft am Mini-PC (`https://desktop-l99h3an.tail74f2e6.ts.net:8445/v1`, nur im Tailnet).

## Einrichten am Handy
1. Tailscale-App installieren und mit demselben Konto anmelden.
2. `app-release.apk` aufs Handy bringen und installieren (oder `adb install`).
3. VoiceAffAIrs öffnen → „Mikrofon erlauben“.
4. „Bedienungshilfen öffnen“ → Installierte Apps → VoiceAffAIrs → An. Ist der Schalter ausgegraut: App-Info → Menü (drei Punkte) → „Eingeschränkte Einstellungen zulassen“, dann noch einmal.
5. Für lange Meetings: App-Info → Akku → „Nicht eingeschränkt“.

## Bedienung
- In ein Textfeld tippen → Bubble erscheint am rechten Feldrand.
- Bubble antippen → sprechen → noch einmal antippen → Text steht im Feld.
- Bubble gedrückt halten → Modus Diktat ⇄ Meeting. Im Meeting-Modus nimmt sie lang auf; Stopp über die Bubble oder die Benachrichtigung. Das Transkript liegt danach in der App unter „Meetings“.

## Bauen
`JAVA_HOME=<JDK 17> ./gradlew testDebugUnitTest lintDebug assembleRelease` → `app/build/outputs/apk/release/app-release.apk` (AGP 8.5.2, Gradle 8.7 mit Prüfsumme, compileSdk/targetSdk 34, keine Laufzeit-Bibliotheken).

## Sicherheitsgrenze
- Reagiert nur auf Fokus/Antippen editierbarer Felder, nie auf Passwortfelder.
- Feldinhalte nur im Speicher fürs Einfügen, nie protokolliert oder gespeichert.
- Ton geht nur an die eingetragene https-Adresse (keine Klartext-Verbindungen, kein Schlüssel).
- Keine Sicherung, kein Geräteumzug der Daten.
