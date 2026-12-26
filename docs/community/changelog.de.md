---
hide:
  - edit
---

# Änderungsprotokoll

Alle wichtigen Änderungen an Axioval MCS werden hier dokumentiert.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Paket- und Schemakompatibilität folgt nach einem Release [Semantic Versioning](https://semver.org/).

## [Unveröffentlicht]

## [0.2.0] - 2026-12-26

### Das Format

- **Das Format ist Daten** (#19). `contract/` hält es fest: ein JSON-Schema der Dokumente und Register der Prüfungen, Messwerte und Beziehungen mit Parametern und Texten. Pkl-Module und Referenzseiten entstehen daraus, und die Engine setzt es durch. Der Python-Binder, der dasselbe ein zweites Mal sagte, entfällt.
- **Eine Konformitätssuite** (#16, #19): 758 Pakete und 76 Archive, die ein Leser annehmen oder ablehnen muss, mit dem Digest jedes gültigen Dokuments.
- **Formatversionen** (#21). `schemaVersion` ist die niedrigste Version, die ein Dokument braucht. Alles, was Engine 0.11.0 liest, ist 0.1.0 und bleibt gültig. Version 0.2.0 ergänzt festgelegte Pakete, Tests in Paketen, die Ausdrücke `power`, `exp`, `ln`, `log10`, `extract`, `toNumber`, `daysBetween` und `addMonths`, weitere Angaben des Selektors `source` und mehrere Messwerte und Elementlisten.
- **Normalform und Digest** (#20). Vorgaben dürfen ausgeschrieben werden; sie sagen nichts und ändern keinen Digest.
- **Festgelegte Definitionspakete** (#20): Ein Regelsatz nennt eine Bibliothek mit Id, Version und Digest und nimmt keinen anderen Inhalt an.
- **Tests in Paketen** (#24): Modelle mit den Objekten, die jede Regel finden muss.
- Gelockert: `unitDimension` ist optional und darf ein einfacher Name wie `length` sein; ein Ordner darf die Id einer Regel haben; Bereiche dürfen verschiedene Einheiten einer Dimension verwenden.

### Archive

- **Aufbau 0.2.0** (#22). Die normalisierten Dokumente sind das Paket, Pkl-Quelltexte sind freiwillig. Genannte Dateien liegen unter `files/`, Liesmich und Lizenz unter `about/`, Tests unter `tests/`. Leser lesen weiter den Aufbau 0.1.0.

### Erstellen

- **Das Pkl-Paket `axioval.mcs`** (#23): `package://axioval.github.io/mcs/axioval.mcs@0.2.0` einbinden, statt die Schemas zu kopieren. Ein Eintrag übernimmt seine `id` aus seinem Schlüssel.
- **Das Werkzeug `mcs`** ersetzt `validate.py` und das alte `mcs.py`: `check`, `pack`, `verify` und `inspect`, als eine Datei `mcs.pyz` in der Veröffentlichung. Dokumente dürfen JSON sein. Was ein Paket bedeutet, prüft die Engine.
- Das Manifest `axioval.json` nennt nur noch die Dateien: `ruleset` und `definitions`.
- Entfallen: `Expressions.EnumLiteralValue` (stattdessen `Values.EnumValue`), die Hilfsfunktionen `normalized...` und der Geometrieadapter, dessen Namen keine Engine kannte.
- Die Beispiele sind echten IFC-Namen zugeordnet und enthalten Tests.

### Lizenz

- Schemas, Beispiele und Dokumentation stehen unter Apache-2.0 statt AGPL-3.0-or-later (#18), damit jeder das Format übernehmen kann. Die Python-Werkzeuge in `scripts/` und ihre Tests bleiben unter AGPL-3.0-or-later.

### Auf dem Weg zu 0.2.0

Die folgenden Einträge entstanden, als das Format noch in den Pkl-Modulen und einem Python-Binder stand. Was sie über das Format sagen, gilt; die genannten Dateien gibt es teils nicht mehr.

- Ausdrücke und abgeleitete Werte wie in der prüfenden Anwendung: `Expressions.pkl` typisiert jede Art von Ausdrucksknoten, Parameter mit `kind: expression`, den Selektor `expression` und die abgeleiteten Werte `values` eines Regelsatzes. Normalisiertes JSON folgt bytegenau der Ausgabe der prüfenden Anwendung; der Binder lehnt unbekannte Arten und Felder, zu tiefe oder zu große Ausdrücke, unbekannte Konzepte und Werte, unzulässige Parameter- und Regelergebniszugriffe sowie Zyklen ab. Die goldenen Ausdrucksfixtures liegen in `tests/fixtures/expression`, das Beispiel `examples/expressions` leitet die Neigung einer Rampe ab.
- Dokumentationsseite mit MkDocs Material und GitHub-Pages-Bereitstellung.
- Wiederverwendbare Vokabularkomponenten `ObjectTypeDefinition`, `PropertyDefinition` und unabhängige `PropertySetDefinition`.
- Kanonische Varianten `ObjectTypeReferenceValue` und `PropertyReferenceValue`.
- Optionale genaue Property-Set-Qualifizierung ohne Eigentum von Eigenschaften.
- `referencedValueKind`-Beschränkungen für typisierte Eigenschaftsreferenz-Parameter.
- Vollständiges Lernbeispiel DIN 276 KG 331 für Objekttyp sowie strenge `LoadBearing`- und containerunabhängige `IsExternal`-Anforderungen.
- Negative Tests für unbekannte Konzepte und nicht passende Eigenschaftsarten.
- Leitfaden für Mitwirkende, Roadmap, AGPL-Lizenz und GitHub-Sponsors-Konfiguration.
- Barrierefreie lokale SVG-Diagramme mit getrennten breiten und mobilen Kompositionen.
- Eine Build-Prüfung für Prosa, die Halbgeviert- und Geviertstriche in Repository-Markdown ablehnt.

### Geändert

- Der `defaultValue` eines Parameters erfüllt `required` (#14), wie in der Engine: Eine Regelinstanz darf einen Pflichtparameter mit Vorgabewert weglassen, nur ein Pflichtparameter ohne Vorgabewert muss angegeben werden. Bestehende Pakete binden unverändert. Die Schemareferenz dokumentiert außerdem, dass eine Regeldefinition die vollständige Parametersignatur ihrer Fähigkeit deklariert.
- Selektoren für Entitätstypen referenzieren nun wiederverwendbare Objekttypkonzepte, statt rohe externe Typ-System-/Namenspaare zu wiederholen.
- Das minimale Eigenschaftsbeispiel verwendet eine kanonische Eigenschaftsreferenz statt `propertySet` und `property` als gleichrangige Zeichenkettenparameter zu behandeln.
- Die normalisierte Ausgabe eines Definitionspakets enthält nun Objekt-, Eigenschafts- und Property-Set-Kataloge.
- IFC-Entitätsbindungen verwenden nun die semantische HTTPS-Typsystemidentität der jeweiligen Version aus `openbim.ifc@0.2.0`; Eigenschafts- und Set-Beispiele bleiben im Projekteigennamensraum, bis paket-eigene PSD/QTO-Vorkommen veröffentlicht sind.
- Die öffentliche Seite beginnt nun mit einer dreiseitigen Bilderreise in einfacher Sprache und hält Referenzmaterial für Werkzeugentwickler getrennt.
- Tutorial-Quelltext und Validierungsbefehle sind standardmäßig eingeklappt, bleiben aber statisch hervorgehoben und bei Bedarf verfügbar.

### Behoben

- Die `axioval:capability.expression`-Definitionen in `tests/fixtures/fixed-parameter.pkl` und `examples/expressions` deklarieren die vollständige Parametersignatur der Fähigkeit einschließlich der optionalen Parameter `deviation` und `message` (#14).
- Apple-Pkl-Codeblöcke verwenden nun einen dedizierten serverseitigen Lexer, einschließlich benutzerdefinierter Zeichenkettenbegrenzer beliebiger Länge, und der Dokumentationsbuild schlägt fehl, wenn sie wieder als unformatierter Text erscheinen.
- Die Validierung von Definitionsvorgaben überschattet beim Binden nicht mehr das aktive Regelwerkdokument.

### Sicherheit

- Die sandboxgeschützte Pkl-Auswertung erlaubt prüfsummengebundene Paketmodule und deren erforderliche, auf Paket-Hosts begrenzte HTTPS-Metadaten und Release-Assets. Beliebige HTTPS-, Datei- und Umgebungsressourcen sowie Zugriffe außerhalb des Repository-Stammverzeichnisses bleiben gesperrt. Die Prüfung löst ein kopiertes Projekt mit leerem Cache auf und verlangt, dass die erzeugte Abhängigkeitssperre bytegenau den eingecheckten Daten entspricht.
- Die Normalisierung lehnt unbekannte Objekt-, Eigenschafts- und Property-Set-IDs, nicht passende referenzierte Eigenschaftsarten und nicht aufgelöste strenge Container-Qualifizierer ab.

## [0.1.0] - 2026-08-31

### Hinzugefügt

- Erste Pkl-Autorenmodule für Typen, Werte, Selektoren, Definitionen und Regelwerke.
- Statischer `axioval.json`-Registry-Manifestvertrag.
- Auf das Repository begrenzte Pkl-Auswertung und deterministische normalisierte Snapshots.
- Fail-closed Binder für paket-, definitions-, selektor- und parameterübergreifende Dokumente.
- Minimales Nicht-Produktionspaket und CI-Validierungsablauf.

[Unveröffentlicht]: https://github.com/axioval/mcs/compare/49a2d765fe9a6a5b2f9cbf650500c30b9d6068d3...HEAD
[0.1.0]: https://github.com/axioval/mcs/commit/49a2d765fe9a6a5b2f9cbf650500c30b9d6068d3
