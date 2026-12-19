# Wolfenstein 3D im Browser

Die JavaScript-Engine liest die DOS-Vollversion direkt im Browser. Die AdLib-Musik wird über Nuked-OPL3 (WebAssembly) erzeugt. `WOLF3D.EXE`, `CONFIG.WL6` und DOS-Spielstände werden nicht benötigt. Neue Spielstände liegen im lokalen Speicher des Browsers, getrennt nach Adresse und Port.

## Lokal starten

Python 3.12 oder neuer. Im Verzeichnis `WOLF-Web`:

```bash
python3 start.py
```

Beim ersten Start lädt der Build den festgelegten Quellstand von GitHub, prüft die SHA-256-Prüfsumme und erstellt `dist/`. Anschließend funktioniert das Spiel offline. Nach Änderungen `python3 build.py` ausführen und die Seite neu laden.

[http://127.0.0.1:8081/](http://127.0.0.1:8081/) öffnen, **Spiel starten** anklicken, Episode und Schwierigkeitsgrad auswählen. Über **Level wählen** ist ein direkter Einstieg möglich.

Der Server sucht die folgenden Dateien in `../WOLF/` (änderbar mit `WOLF_DATA`):

```text
AUDIOHED.WL6  AUDIOT.WL6   GAMEMAPS.WL6  MAPHEAD.WL6
VGADICT.WL6   VGAGRAPH.WL6 VGAHEAD.WL6   VSWAP.WL6
```

Wenn keine Daten auf dem Server liegen, lassen sich die acht Dateien gemeinsam im Browser auswählen. Diese Auswahl wird nicht hochgeladen und ist beim Neuladen erneut nötig.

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

## Docker

```bash
docker build -t ghcr.io/eumelnet/wolf:v1.0.0 .
docker run --rm -p 127.0.0.1:8081:8080 ghcr.io/eumelnet/wolf:v1.0.0
```

Das Image enthält keine Spieldaten. Für automatisches Laden ein Verzeichnis mit ausschließlich den acht Dateien über `-v /pfad/zu/wl6:/usr/share/nginx/html/data:ro` einbinden. Der Webserver liefert alle Dateien dieses Verzeichnisses aus.

## Kubernetes

Das Manifest setzt den vorhandenen Namespace `spiele`, die StorageClass `local-path` und ein für den Cluster lesbares Image voraus. Bei einem anderen Image-Namen den Tag in `k8s/deployment.yaml` anpassen.

```bash
docker push ghcr.io/eumelnet/wolf:v1.0.0
kubectl apply -f k8s/deployment.yaml
kubectl -n spiele rollout status deployment/wolf-web
kubectl -n spiele port-forward svc/wolf-web 8081:80
```

Der Service ist clusterintern. Der eigene PVC `wolf-data` kann für die Dateiauswahl im Browser leer bleiben. Zum automatischen Laden mit einem temporären Schreib-Pod die acht genannten Dateien in das Stammverzeichnis des PVC kopieren. Bei externem Zugriff auch `/data/` durch die Anmeldung schützen.

## Quellen und Lizenzen

Diese Browseranpassung steht unter GPL-2.0-or-later. Sie basiert auf [Wolf3D Browser von id Software](https://github.com/id-Software/wolf3d-browser) und dem [Wolf3D Scriptable Port](https://github.com/wend3l/wolf3d-scriptable-port/tree/1797627b8faf4c6a8c0e0b7f5edbebb3cc79276f). `build.py` übernimmt die JavaScript-Engine, den WL6-Leser und die Bedienoberfläche. `web.js` ersetzt den Scriptable-Start, lädt lokale Daten und unterstützt die abweichenden VGA-Grafiknummern der WL6-Version mit 159 Indexeinträgen. `web.css` ergänzt das Desktop-Layout.

Der Webserver stellt die Lizenztexte und Quellen unter `/LICENSE`, `/NOTICE.md`, `/upstream.tar.gz` und `/web-source.tar.gz` bereit. Die Original-Spieldaten sind separat erforderlich.
