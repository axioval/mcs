---
hide:
  - edit
---

# Änderungsprotokoll

Alle wichtigen Änderungen an Axioval MCS werden hier dokumentiert.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Paket- und Schemakompatibilität folgt nach einem Release [Semantic Versioning](https://semver.org/).

## [Unveröffentlicht]

- Dokumentiert: Eine Regel zu einer Rolle, die ein Modell nirgends angibt, bleibt in
  diesem Modell unentschieden und besteht nicht.

## [0.4.0] - 2026-12-31

### Das Format

Version 0.4.0 ergänzt nur. Jedes gültige Dokument bleibt gültig und behält Version und Digest.

- **Rollen**: Ein Definitionspaket deklariert in `roles`, was Regeln mit ihren Objekten meinen, etwa eine tragende Wand, ohne ein Modellschema zu nennen; der Selektor `role` wählt sie (#26). Eine Eigenschaft darf ohne externe Namen deklariert werden.
- **Neutrale Arten**: Der Selektor `objectKind` wählt die Objekte einer Art, die jedes Format kennt, etwa alle Bauteile, ohne eine Klasse oder eine Rolle zu nennen.
- **Zuordnungen**: Ein mit den Modellen geliefertes Paket sagt in `mappings` für ein Typsystem, welcher Selektor eine Rolle erkennt und welcher Ausdruck eine Eigenschaft liest (#27). Zuordnungen eines Formats, eines Büros und eines Projekts gelten nacheinander. Ein Test nennt die, mit denen seine Modelle gelesen werden.
- **Auswahl überall**: Jeder Parameter eines Messwerts, der Objekte nennt, nimmt einen Selektor der Regel. `alignment`, `levels`, `roof` und andere nahmen nur Klassennamen.
- Der Parameter `overall` eines Messwerts heißt „Gesamtmaß“: In `door_clear_width` ist er eine Breite, in `door_clear_height` eine Höhe.

Der Aufbau eines Archivs bleibt 0.2.0.

## [0.3.0] - 2026-12-30

### Das Format

Version 0.3.0 ergänzt nur. Jedes gültige Dokument bleibt gültig und behält Version und Digest.

- **Selektoren, die Fehlendes benennen**: `certain` nimmt einen Selektor und lässt ein Objekt unentschieden, wenn eine fehlende Angabe der Quelle ändern könnte, ob es ausgewählt ist.
- **Was eine Regel einsetzt**: In einem Ausdruck steht `@name` für einen Parameter der Vorlage, anstelle eines Merkmals, eines Objekttyps oder eines Schritts in einem Pfad. So dient eine Vorlage jedem Merkmal, jedem Objekt und jedem Pfad, den eine Regel nennt. In einer `zone`, im Lichtraumprofil von `envelope_intrusions` und in der Richtung eines Messwerts steht es für einen Text.
- **Objekte, die ein Element nennt**: Ein Aggregat läuft mit `{"kind": "member", "field": "other"}` über die Objekte, die ein Feld eines gemessenen Elements nennt, und liest alles über sie.
- **Tests auf einem Grundstück**: Ein Pakettest nennt neben seinen Modellen `terrain`, `zones` und `pointClouds`. So werden auch Regeln zu Gelände, Grundstücken, Baugebieten und Gebautem getestet.
- **Namen in mehreren Sprachen**: Das `label` eines Ausdrucksknotens nimmt auch einen Text mit Übersetzungen, damit Befunde ihn in der Sprache der Lesenden nennen.
- **Einheiten**: Ein Parameter eines Messwerts nennt mit `unit` die Einheit seiner Zahl. Winkel, Flächen, Volumen und Anteile haben eine eigene Art. Ein Winkel nimmt die bloße Zahl einer Regel als Grad.
- **Beschriftungen**: Das Verzeichnis der Messwerte beschriftet jeden Parameter auf Englisch und Deutsch.
- **Tabellen in Stufen**: Ein `lookup` sagt in `steps`, dass die Zeilen einer Zahlenspalte bis zu, unter, ab oder über der Zahl in der Zelle gelten. Die nächste Stufe zählt, eine leere Zelle ist das offene Ende.
- **Gelieferte Messwerte**: Ein Definitionspaket erklärt in `measurements`, was eine Engine nicht messen kann. Wer prüft, liefert die Ergebnisse eines anderen Programms als Datei neben dem Modell. Regeln lesen sie im reservierten Set `axioval:supplied`; `measurements.schema.json` beschreibt die Datei.
- **Wege**: `narrowest_width` ist die kleinste freie Breite einer Fläche, auf der man geht, `narrow_places` nennt jede engere Stelle. `route_legs` nennt, was der kürzeste Weg aus einem Raum durchquert, `passing_routes` die Wege anderer Räume, die an einem Objekt vorbeiführen, und `reached_spaces` die Räume, die man durch Türen und Öffnungen erreicht.
- **Seiten eines Laufs**: `flight_sides` nennt für jede Seite eines Treppen- oder Rampenlaufs, wie hoch und auf welchem Anteil sie gesichert ist und wie tief es daneben hinabgeht.
- **Entlang einer Linie**: `line_spacing` nimmt `along`, `bends` nennt die Biegungen eines Rohrs, eines Kabels oder eines Stabs.
- **Gelände, Volumen und Wasser**: `terrain_distances` nennt die Höhe eines Objekts über dem Gelände. `volume_between`, `volume_below_ground`, `volume_above_ground` und `earthwork_volume` messen Teile von Körpern, `water_basins` das Wasser, das ein Boden oder Dach hält.
- **Auswahl**: Wogegen ein Wert gemessen wird, kann ein Selektorparameter der Regel oder mit `@anchor` das geprüfte Objekt sein.
- **Ganze Grundrisse**: `farthest_distance`, `overhangs`, `joined_outline`, `centroid` und `centre_distance`.
- **Körper**: `body_quality` nennt, ob ein Körper geschlossen und aus einem Stück ist, `embedded_stretches`, wie weit er in anderen Objekten steckt, `member_ends` beide Enden eines Bauteils, `ladder_rungs` die Sprossen einer Leiter, `facing_gaps` die Abstände gegenüberliegender Körper und `layer_junctions`, ob Schichten am Stoß durchlaufen.
- **Geräte** erreichen ein Feld vor sich: `field_angle`, `field_axis`, `field_turn_property` und `least_range` der Werte `effective_…`.
- **Trassen**: `alignment_crossings`, `alignment_spacing`, `alignment_pieces`, `sections_along`, `sight_field_bodies` und `sight_distances`; `envelope_intrusions` nimmt `widening` und `cant`, `available_sight_distance` nimmt `over`, `max_along` und `min_along` lesen `height`.
- **Aussicht, Scans und Blitzschutz**: `view_angle`, `sky_share` und `window_views` nennen, was ein Raum durch seine Fenster sieht, `scan_flatness` und `scan_lean`, wie eine Fläche gebaut wurde, `strike_places`, wo ein Blitz an den Fangeinrichtungen vorbei einschlagen kann.
- **Leuchtdichte**: `luminance` nennt von 0 bis 1, wie hell die Farben eines Objekts sind.
- **Umwehrungen**: Die Elementlisten `barrier_openings`, `footholds` und `underside_gaps` nennen die größte Kugel, die durch ein Geländer passt, die Teile, auf die man treten kann, und den Spalt darunter; `handrail_ends` nennt jedes Ende eines Handlaufs und worauf es trifft.
- **Flächen**: `surface_distances` nennt den senkrechten Abstand zweier Flächen an jeder Stelle.
- **Achsen**: `body_station` ist die kleinste oder größte Station eines Körpers, `alignment_distances` nennt die lichten Abstände entlang einer Achse zu anderen Körpern.
- **Gemeinsame Bereiche**: Die Werte `counterpart_…` zur Überdeckung nehmen `shared_with`, `meeting`, `gap` und `between` und fragen so, was den gemeinsamen Bereich zweier Objekte überdeckt.
- **Orte**: `guard_edges`, `steps`, `runs`, `edge_curves`, `rail_extensions`, `rail_gaps`, `landings` und `clear_widths` nennen, wo ihre Elemente liegen, ebenso die neuen Listen zu Umwehrungen und Flächen. `steps`, `edge_curves`, `barrier_openings`, `footholds` und `handrail_ends` geben jedem Element einen `key`, der von einer Lieferung zur nächsten bleibt, `guard_edges` mit `corner`. Leser einer früheren Version weisen diese Felder ab und lesen sie nicht falsch.

Der Aufbau eines Archivs bleibt 0.2.0. Der Vertrag von 0.2.0 bleibt unter seiner Version veröffentlicht.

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
