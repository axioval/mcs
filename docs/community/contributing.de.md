---
hide:
  - edit
---

# Zu Axioval MCS beitragen

Vielen Dank, dass Sie den herstellerneutralen Vertrag für Erstellung und Austausch verbessern. Vertragsänderungen betreffen Paketautoren, Registries und prüfende Anwendungen. Beiträge brauchen daher ausführbare Nachweise, nicht nur Text.

## Vor einer Änderung

1. Suchen Sie bestehende Issues und die [Roadmap](https://github.com/axioval/mcs/blob/main/ROADMAP.md).
2. Erläutern Sie, welche Schicht sich ändert: Vokabular, Vorlage, Instanz, Manifest, Normalisierung oder Anwendungsfähigkeit.
3. Beschreiben Sie Folgen für Kompatibilität und Sicherheit.
4. Verlinken Sie bei fachlichen Behauptungen nach Möglichkeit eine maßgebliche öffentliche Quelle und unterscheiden Sie normative Anforderungen von Beispielen.

## Repository-Grenzen

- `contract/` hält das Format fest. Alles andere folgt ihm.
- `conformance/` enthält, was ein Leser annehmen und ablehnen muss.
- `schema/` entsteht mit `scripts/pkl_schema.py` aus dem Vertrag; nur `schema/adapters/` ist von Hand geschrieben.
- `examples/` und `conformance/` sind die **einzigen** Orte für konkrete Regeln.
- Produktive Regelwerke liegen in getrennten Repositories.
- IFC-Parsing, Geometrie und Prüfalgorithmen gehören nicht hierher.
- Axioval-eigene Pakete erhalten kein Registry- oder Vertrauensprivileg.

## Entwicklungsumgebung

Voraussetzungen:

- Pkl `0.32.1` (in `.pkl-version` festgelegt);
- Python 3.11 oder neuer; und
- [`uv`](https://docs.astral.sh/uv/) für temporäre Werkzeuge.

Schema-Sperre ausführen:

??? example "Quelltext oder Befehle anzeigen"
    ```bash
    PATH="$HOME/.local/bin:$PATH" ./scripts/check.sh
    ```

Dokumentation genau wie CI bauen und linten:

??? example "Quelltext oder Befehle anzeigen"
    ```bash
    npx --yes markdownlint-cli2@0.18.1
    python -m pip install --disable-pip-version-check -r requirements-docs.txt
    mkdocs build --strict
    ```

Python-Änderungen linten und formatieren:

??? example "Quelltext oder Befehle anzeigen"
    ```bash
    uvx ruff format scripts tests
    uvx ruff check scripts tests
    ```

## Das Format ändern

Die meisten Änderungen beginnen in der Engine, die etwas Neues kann. In einem Arbeitsverzeichnis von `axioval/engine` neben diesem schreibt `scripts/mcs_contract.py propose ../mcs` nach `contract/`, was sie hat und dem Vertrag fehlt. Danach hier:

1. Prüfen Sie den Vorschlag. Geben Sie jedem neuen Teil ein `x-since` mit der kommenden Formatversion und eine Beschreibung; die deutsche steht in `contract/mcs.schema.de.json`.
2. Erhöhen Sie `x-version`, die `$id`s und die Version in `schema/PklProject`, falls die letzte Version veröffentlicht ist, und kopieren Sie deren Vertrag nach `docs/contract/<version>/`, damit er veröffentlicht bleibt.
3. Führen Sie `scripts/pkl_schema.py` aus.
4. Ergänzen Sie Konformitätsfälle: einen, der den Teil verwendet, und einen je Art, es falsch zu machen. `scripts/conformance.py --write` trägt Versionen und Digests ein.
5. Committen Sie, legen Sie den Commit in der Engine mit `scripts/mcs_contract.py pin ../mcs` fest und erhöhen Sie den Stand der Engine in `.github/workflows/validate.yml`.

Ein gültiges Dokument bleibt gültig: Eine neue Version fügt nur hinzu. Was ein Leser einer älteren Version falsch verstünde, muss die neue Version verlangen.

## Veröffentlichen

Committen Sie `docs/axioval.mcs@<version>`, das `scripts/release.sh` schreibt, und pushen Sie dann das Tag `v<version>`. Der Workflow baut das Pkl-Paket und `mcs.pyz`, vergleicht sie mit dem Committeten und veröffentlicht sie.

## Modellierung von Eigenschaften und Objekten

Bevorzugen Sie stabile kanonische Konzepte plus ausdrückliche externe Bindungen.

- Lassen Sie ein Property Set keine Eigenschaft besitzen.
- Verwenden Sie einen optionalen Property-Set-Qualifizierer nur, wenn die genaue Platzierung normativ ist.
- Halten Sie Darstellungsordner kosmetisch.
- Legen Sie erwartete Informationen in einer Regelbehauptung ab, nicht in der Anwendbarkeit, wenn dadurch verletzende Objekte verborgen würden.

## Dokumentationsstil

Die Pages-Seite wird aus `docs/` mit MkDocs Material gebaut. Verwenden Sie:

- kurze, auf Aufgaben ausgerichtete Seiten;
- einfache Sprache auf Startseite und Einstiegsreise;
- lokale zugängliche SVG-Diagramme mit lesbaren mobilen Varianten;
- eingeklappte Quelltextbereiche in Schritt-für-Schritt-Tutorials;
- keine Halbgeviert- oder Geviertstriche in Repository-Markdown;
- Hinweise zu Vertrauensgrenzen und normativen Einschränkungen;
- vollständige geprüfte Beispiele statt Pseudo-APIs;
- Verweise auf maßgebliche Spezifikationen für fachliche Behauptungen; und
- Diagramme nur, wenn sie Datenfluss oder Eigentum verdeutlichen.

## Pull Requests

Halten Sie Änderungen prüfbar und atomar. Beschreiben Sie:

- das Verhalten vorher und nachher;
- den vermiedenen Fehlermodus;
- ausgeführte Befehle und ihre echten Ergebnisse; und
- Migrations- oder Rollback-Überlegungen.

Mit einem Beitrag stimmen Sie zu, dass Ihr Beitrag unter [Apache-2.0](https://github.com/axioval/mcs/blob/main/LICENSE) lizenziert ist, in `scripts/` und `tests/` unter [AGPL-3.0-or-later](https://github.com/axioval/mcs/blob/main/scripts/LICENSE).
