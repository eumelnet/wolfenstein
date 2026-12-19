# Wolfenstein 3D im Browser

[Schnellstart](#lokal-starten) · [Steuerung](#steuerung) · [Cheats](CHEAT.md) · [Docker](#docker) · [Kubernetes](#kubernetes)

Spiele alle sechs Episoden der DOS-Vollversion in Firefox oder Chromium. Die JavaScript-Engine lädt Karten, Grafiken und Sound direkt aus deinen WL6-Dateien. Nuked-OPL3 (WebAssembly) erzeugt die AdLib-Musik. Ein DOS-Emulator ist nicht erforderlich.

**Du brauchst die acht [Spieldateien](#spieldateien) deiner eigenen Vollversion.** Sie sind weder im Repository noch im Docker-Image enthalten. Du kannst sie beim Start im Browser auswählen oder vom Webserver laden lassen.

## Lokal starten

Starte im Projektverzeichnis den lokalen Webserver mit Python 3.12 oder neuer:

```bash
python3 start.py
```

Beim ersten Start lädt der Build den festgelegten Quellstand von GitHub, prüft die SHA-256-Prüfsumme und erstellt `dist/`. Anschließend funktioniert das Spiel offline. Nach Änderungen `python3 build.py` ausführen und die Seite neu laden.

[http://127.0.0.1:8081/](http://127.0.0.1:8081/) öffnen, **Spiel starten** anklicken, Episode und Schwierigkeitsgrad auswählen. Über **Level wählen** ist ein direkter Einstieg möglich.

## Spieldateien

Standardmäßig sucht der Server im Nachbarverzeichnis `../WOLF/` nach diesen Dateien. Unter Linux muss die Großschreibung stimmen:

```text
AUDIOHED.WL6  AUDIOT.WL6   GAMEMAPS.WL6  MAPHEAD.WL6
VGADICT.WL6   VGAGRAPH.WL6 VGAHEAD.WL6   VSWAP.WL6
```

Liegt das Spiel in einem anderen Verzeichnis oder ist Port 8081 belegt, kannst du beide Werte beim Start ändern:

```bash
WOLF_DATA="$HOME/Spiele/WOLF" PORT=8082 python3 start.py
```

Öffne in diesem Beispiel [http://127.0.0.1:8082/](http://127.0.0.1:8082/). Wenn der Server die Dateien nicht findet, wähle alle acht gemeinsam im Browser aus. Die Dateien bleiben auf deinem Gerät. Nach dem Neuladen musst du sie erneut auswählen.

## Steuerung

Auf einem Touchscreen kannst du die eingeblendeten Tasten verwenden. Über **Vollbild** vergrößerst du die Spielansicht.

| Taste | Aktion |
| --- | --- |
| ↑ / ↓ | Vorwärts / rückwärts |
| ← / → | Drehen |
| Z + ← / → | Seitwärts gehen |
| Umschalt | Rennen |
| X oder Strg | Feuern |
| Leertaste | Tür öffnen, Schalter bedienen, Geheimwand schieben |
| 1–4 | Waffe wählen |
| P | Pause |

## Spielstände

Während des Spiels öffnest du **Optionen → Save Game** zum Speichern und **Optionen → Load Game** zum Laden. Spielstände bleiben im jeweiligen Browserprofil und sind an Protokoll, Hostname und Port gebunden. Wenn ein Spielstand fehlt, prüfe zuerst, ob du dieselbe Adresse wie beim Speichern geöffnet hast. Beim Löschen der Website-Daten gehen die Spielstände verloren.

Die Browserfassung verwendet weder `WOLF3D.EXE` noch `CONFIG.WL6` oder die alten DOS-Spielstände `SAVEGAM*.WL6`.

## Cheats

Unter **Optionen → Cheats** findest du fünf Spielhilfen. [CHEAT.md](CHEAT.md) erklärt ihre Wirkung und die Levelauswahl.

## Docker

```bash
docker run --rm -p 127.0.0.1:8081:8080 ghcr.io/eumelnet/wolfenstein:v1.0.0
```

Das Image enthält keine Spieldaten. Für automatisches Laden ein Verzeichnis mit ausschließlich den acht Dateien über `-v /pfad/zu/wl6:/usr/share/nginx/html/data:ro` einbinden. Der Webserver liefert alle Dateien dieses Verzeichnisses aus.

Der [GitHub-Actions-Workflow](.github/workflows/docker.yml) veröffentlicht Pushes auf `main` als `ghcr.io/eumelnet/wolfenstein:latest` und Git-Tags wie `v1.0.0` unter dem entsprechenden Image-Tag. Pull Requests und manuelle Starts prüfen nur den Build. Lokal kannst du das Image mit `docker build -t wolfenstein:local .` bauen.

## Kubernetes

Das [Manifest](k8s/deployment.yaml) erstellt das Deployment `wolf-web`, einen ClusterIP-Service und den PVC `wolf-data`. Es setzt den Namespace `spiele`, die StorageClass `local-path` und Lesezugriff des Clusters auf das veröffentlichte Image voraus.

```bash
kubectl apply -f k8s/deployment.yaml
kubectl -n spiele rollout status deployment/wolf-web
kubectl -n spiele port-forward svc/wolf-web 8081:80
```

Der Service ist clusterintern. Der eigene PVC `wolf-data` kann für die Dateiauswahl im Browser leer bleiben. Zum automatischen Laden mit einem temporären Schreib-Pod die acht genannten Dateien in das Stammverzeichnis des PVC kopieren. Bei externem Zugriff auch `/data/` durch die Anmeldung schützen.

## Quellen und Lizenzen

Diese Browseranpassung steht unter GPL-2.0-or-later. Sie basiert auf [Wolf3D Browser von id Software](https://github.com/id-Software/wolf3d-browser) und dem [Wolf3D Scriptable Port](https://github.com/wend3l/wolf3d-scriptable-port/tree/1797627b8faf4c6a8c0e0b7f5edbebb3cc79276f). `build.py` übernimmt die JavaScript-Engine, den WL6-Leser und die Bedienoberfläche. `web.js` ersetzt den Scriptable-Start, lädt lokale Daten und unterstützt die abweichenden VGA-Grafiknummern der WL6-Version mit 159 Indexeinträgen. `web.css` ergänzt das Desktop-Layout.

Der Webserver stellt die Lizenztexte und Quellen unter `/LICENSE`, `/NOTICE.md`, `/upstream.tar.gz` und `/web-source.tar.gz` bereit. Die Original-Spieldaten sind separat erforderlich.
