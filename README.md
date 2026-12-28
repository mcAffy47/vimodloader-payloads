# VIModLoader – Community-Quelle für PS5 Payload Manager

Inoffizieller Katalog, der die unveränderten Original-ELF-Dateien von flashierpeak verlinkt.
Aktuell: Beta 0.34 vom 28.12.2026.

## Einrichtung
1. Auf GitHub ein öffentliches Repository namens `vimodloader-payloads` erstellen (Branch main).
2. ZIP entpacken und alle enthaltenen Dateien samt .github/workflows und tests ins Repository hochladen.
3. In Settings → Actions → General GitHub Actions zulassen. Der Workflow benötigt Schreibrechte für das Repository.
4. Unter Actions → VIModLoader JSON aktualisieren → Run workflow einmal starten.
5. In PS5 Payload Manager → Settings → Manage Sources → Add Source diese URL hinzufügen :

`https://raw.githubusercontent.com/mcAffy47/vimodloader-payloads/main/payloads.json`

Die Adresse funktioniert erst, nachdem die Dateien öffentlich hochgeladen wurden.

## Updates
GitHub Actions prüft alle 2 Stunden neue Releases, einschließlich Betas. GitHub kann geplante Läufe verzögern.
Die jeweilige ELF wird direkt von der Originalquelle geladen, die SHA-256-Prüfsumme stammt aus den GitHub-Release-Metadaten oder wird aus dem Download berechnet. Bei mehreren passenden Dateien im selben Release bleibt der vorherige Katalog erhalten.
Der Katalog nutzt eine stabile ID und sortierbare Versionsangaben (z. B. 0.34-beta). Payload Manager kann ein Update erst nach Aktualisierung der Quelle anzeigen; keine ELF wird automatisch gestartet.

## Hinweise
Nur Story-Modus. Beta 0.34 enthält Korrekturen für Firmware 14.42 und GTA VI 01.003.001; die Funktion des Fixes war laut Release zum Zeitpunkt der Erstellung noch nicht bestätigt. Abstürze und Kernel-Panics sind möglich. Sichere Spielstände, bevor du den Loader startest. Prüfe bei jedem Update die Kompatibilität in den Original-Releases.
- Quelle: https://github.com/flashierpeak/VIModLoader/releases
- Format: https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md
