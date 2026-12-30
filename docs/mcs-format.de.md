# MCS-Containerformat

Eine `.mcs`-Datei ist ein Regelpaket in einer Datei: die Dokumente, die Dateien, die sie nennen, die Tests und auf Wunsch die Quelltexte. Sie enthält Daten und keine Programme.

Diese Seite beschreibt den Aufbau **0.2.0**. Seine Metadaten stehen im Einzelnen in der [Referenz](reference/archive.md).

## Was darin liegt

| Pfad | Inhalt |
| --- | --- |
| `mimetype` | `application/vnd.axioval.mcs+zip`, ohne Zeilenumbruch; immer zuerst |
| `META-INF/mcs.json` | die Metadaten: welches Paket das ist und jede andere Datei mit Größe und SHA-256; immer an zweiter Stelle |
| `normalized/ruleset.json` | der Regelsatz; eine Bibliothek hat keinen |
| `normalized/definitions/<name>.json` | jedes mitgelieferte Definitionspaket, benannt nach den ersten 16 Hexadezimalziffern des SHA-256 seiner Id |
| `files/<path>` | jede Datei, die ein Dokument nennt: Bilder und Tabellendateien |
| `about/` | Liesmich, Lizenz und Hinweise |
| `tests/<id>.json`, `tests/<folder>/<file>` | die Tests und ihre Dateien: Modelle, Gelände, Zonen, Scans |
| `source/` | auf Wunsch: woraus die Dokumente ausgewertet wurden |

Die Dokumente sind das Paket. Sie liegen in ihrer [Normalform](package-contract.md#normalform-und-digest) vor, daher ist der SHA-256 in den Metadaten der Digest, mit dem ein Definitionspaket festgelegt wird. Werkzeuge lesen sie und brauchen kein Pkl.

Quelltexte liegen bei, wenn ein Paket in Pkl geschrieben ist, damit jeder sie erneut auswerten und vergleichen kann. Um ein Paket zu verwenden, braucht man sie nie.

## Ein Paket, ein Aufbau

Eine ZIP-Datei kann mehrdeutig sein: Zwei Programme sehen darin womöglich verschiedene Dateien. Ein MCS-Archiv hat genau einen Aufbau, und ein Leser lehnt alles andere ab, bevor er etwas schreibt:

- `mimetype` ist unkomprimiert, jede andere Datei mit DEFLATE komprimiert;
- die Dateien liegen lückenlos hintereinander, ohne Zusatzfelder, Kommentare, Verschlüsselung und Daten nach dem Ende;
- jede Datei trägt das Datum 1980-01-01 und ist eine gewöhnliche Datei;
- Namen sind relativ, verwenden `/`, enthalten keine Teile `.` oder `..`, keinen Rückstrich und kein Steuerzeichen, stehen in Unicode NFC und haben höchstens 240 Zeichen, und keine zwei unterscheiden sich nur in der Groß- und Kleinschreibung;
- jede Datei steht in den Metadaten, und alles, was dort steht, ist da;
- jede Datei unter `files/` und jede Datei eines Tests wird von einem Dokument genannt, und alles Genannte ist da.

| Grenze | Wert |
| --- | --- |
| Dateien | 512 |
| eine Datei | 10.000.000 Byte |
| alle Dateien, komprimiert oder nicht | 64 MiB |
| Metadaten | 256 KiB |
| Komprimierung einer Datei | 100 zu 1 |

Dasselbe Werkzeug schreibt dasselbe Paket mit denselben Bytes. Zwei Werkzeuge komprimieren womöglich verschieden; die Digests der Dokumente sind gleich.

## Befehle

??? example "Ein Archiv schreiben, ansehen und prüfen"
    ```bash
    python3 mcs.pyz pack my-rules my-rules.mcs
    python3 mcs.pyz inspect my-rules.mcs
    python3 mcs.pyz verify my-rules.mcs
    ```

`pack` wertet das Paket aus, lässt eine Engine prüfen, was es bedeutet, führt seine Tests aus und schreibt erst dann die Datei. `inspect` gibt die Metadaten so aus, wie sie dastehen, und bestätigt nichts. `verify` lässt die Engine das Archiv prüfen, führt die Tests aus und wertet die Quelltexte erneut aus. Ein Regelsatz, der eine Bibliothek festlegt, ohne sie mitzuliefern, braucht sie dabei: `--definitions library.mcs`.

Die Engine ist das Programm `axioval`. Es liest und schreibt Archive auch selbst: `axioval check --ruleset my-rules.mcs --model building.ifc` prüft ein Modell, und `axioval export --profile mcs` macht aus JSON-Dokumenten ein Archiv.

!!! warning "Vor dem Installieren prüfen"
    Prüfen Sie ein Archiv aus einer Quelle, die Sie nicht selbst verwalten, mit `verify`, bevor Sie es installieren. Ein gültiges Archiv sagt, was darin ist, nicht, wer es geschrieben hat.

## Aufbau 0.1.0

Archive des ersten Aufbaus lieferten immer ihre Pkl-Quelltexte mit und nannten die Dateien eines Pakets nach ihrem Ort darin. Leser von 0.2.0 lesen auch sie. Wer ein Paket erneut packt, erhält den neuen Aufbau.
