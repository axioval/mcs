# Sicheres Teilen

Ein Regelpaket entscheidet, ob ein Gebäude eine Prüfung besteht. Wer es liest, muss sich darauf verlassen können, dass es sagt, was geschrieben wurde, und dass jedes Werkzeug es gleich liest. Diese Seite ist die Vereinbarung dazu. Ein Paket von Axioval erhält weder besondere Rechte noch besonderes Vertrauen.

<div class="diagram-frame" markdown>

![Ein Paket wird untersucht, sicher geöffnet, vollständig geprüft und an ein passendes Werkzeug übergeben](assets/images/trust-path.de.svg)

</div>

## Das Format ist Daten

Das Format steht einmal, in [`contract/`](https://github.com/axioval/mcs/tree/main/contract), und alles andere folgt daraus: die Pkl-Module, die [Referenzseiten](reference/schema.md) und das, was eine Engine durchsetzt.

| Datei | Inhalt |
| --- | --- |
| `mcs.schema.json` | die Dokumente: Regelsatz, Definitionspaket, Test |
| `checks.json` | die Prüfungen, die eine Definition nennen kann, mit ihren Parametern |
| `measured.json` | die Werte und Elementlisten, die eine Engine misst |
| `relationships.json` | die Beziehungen, die ein Pfad neben denen des Modellschemas nehmen kann |
| `manifest.schema.json` | das Manifest eines Paketordners |
| `archive.schema.json` | die Metadaten eines `.mcs`-Archivs |
| `measurements.schema.json` | eine Datei mit [selbst gelieferten Messungen](concepts/supplied-measurements.md) |

Die Schemas sind JSON Schema 2020-12 mit wenigen Zusätzen: `x-since` ist die Formatversion, mit der ein Teil kam, `x-keyed-by` die Angabe, die in einer Zuordnung der Schlüssel ist, `x-unique-by` die Angabe, die in einer Liste nie doppelt vorkommt, `x-references-since` die Version, seit der ein Parameter eines gemessenen Werts `@name` annimmt, `x-parameter-references` die Angaben, die als `@name` einen Parameter der Regel nennen dürfen (`zone.value` die Angabe `value` eines Knotens der Art `zone`), und `x-reserved-sets` die reservierten Eigenschaftsmengen, die mit einer späteren Version kamen. Jede Version steht unter `https://axioval.github.io/mcs/contract/<version>/`.

In `measured.json` ist `unit` eines Parameters die Einheit seiner Zahl: `m`, `m2`, `m3` oder `deg`. Zeigen Sie sie neben dem Wert; ein Parameter ohne Einheit, etwa ein Anteil, ist eine reine Zahl.

## Versionen

Ein Dokument nennt in `schemaVersion` die **niedrigste** Formatversion, die es braucht. Wer nichts Neues verwendet, nennt weiter die alte Version, und Werkzeuge dieser Version lesen es weiter.

- Ein Leser liest jede Version bis zu seiner eigenen.
- Eine spätere lehnt er anhand ihrer Version ab, bevor er etwas anderes ansieht, und sagt, welche Version nötig ist.
- Er lehnt ein Dokument ab, das mehr verwendet als die genannte Version, denn ein Werkzeug dieser Version könnte es nicht lesen.

## Normalform und Digest

Zwei Dateien können dasselbe verschieden sagen: mit ausgeschriebener oder weggelassener Vorgabe oder in anderer Reihenfolge. Die **Normalform** eines Dokuments lässt jede Angabe weg, die `null` ist oder ihrer Vorgabe gleicht, und ist JSON nach [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785). Ihr **Digest** ist `sha256:` und der SHA-256 dieser Bytes.

Der Digest benennt, was ein Dokument sagt. Eine andere Formatierung ändert ihn nicht, ein anderes Wort schon.

??? example "Den Digest eines Dokuments oder Paketordners ausgeben"
    ```bash
    python3 mcs.pyz check my-rules
    ```

## Definitionspakete

Ein Regelsatz nennt jedes Definitionspaket, das seine Regeln verwenden, auf eine von zwei Arten:

- **Mit seiner Id**, wenn er es mitliefert oder es daneben gegeben wird.
- **Festgelegt**, mit Id, Version und Digest. Der Regelsatz prüft dann überall dasselbe und lehnt jeden anderen Inhalt ab, auch unter derselben Version.

Ein Archiv liefert jedes Paket mit, das sein Regelsatz verwendet, oder legt es fest. Was es mitliefert, nennt der Regelsatz. Regelsätze in einem Lauf dürfen nicht verschiedene Versionen eines Pakets verwenden, und ein Leser wählt nie selbst eine von mehreren.

??? example "Eine festgelegte Bibliothek zeigen"
    ```pkl
    definitionPackages {
      new RuleSets.PinnedDefinitions {
        id = "org.example:library"
        version = "2.1.0"
        digest = "sha256:259dd9759d0ea96931b393adc2a44f2c254739e44b0bad76051821b4459d3e25"
      }
    }
    ```

## Was ein Leser ablehnen muss

Die [Konformitätsfälle](https://github.com/axioval/mcs/tree/main/conformance) sagen es Paket für Paket, und jeder nennt, was ihn ablehnt:

| Stufe | Was dafür nötig ist | Beispiel |
| --- | --- | --- |
| `structure` | das Schema | eine fehlende Angabe, eine zu niedrige Version |
| `names` | die Register | ein Messwert, den es nicht gibt |
| `meaning` | eine Engine | eine Zahl mit Text verglichen, eine unbekannte Eigenschaft |
| `archive` | die Datei selbst | Bytes nach dem Ende, eine Datei, die niemand nennt |

Jeder gültige Fall nennt seine Digests. So kann eine zweite Umsetzung zeigen, dass sie dieselben Dokumente liest. Was ein Leser nicht entscheiden kann, lehnt er ab. Er rät nie und lässt nie stillschweigend etwas weg.

## Daten, nie Code

- Eine Definition nennt eine `capability`, eine Prüfung, die eine Engine bereits hat. Ein Paket bringt nie eigene mit.
- Ausdrücke sind endliche Bäume ohne Schleifen und Funktionen; siehe [Mit Ausdrücken rechnen](expressions.md).
- Bilder erklären eine Regel, und keine Prüfung liest sie. Ein SVG mit Skripten, Ereignissen, Formatvorlagen oder Verweisen wird abgelehnt.
- Tabellendateien werden als Daten gelesen. Ihr SHA-256 steht im Dokument.
- Pkl wird ohne Zugriff auf Dateien, die Umgebung und andere Adressen als die seiner festgelegten Pakete ausgewertet.

## Quellen und Zitate

Quellen und Zitate sagen, woher eine Regel stammt. Sie ändern nie, was ausgewählt, gefunden oder berichtet wird, und beanspruchen keine Rechtskraft. Halten Sie die Stelle in der Quelle fest, nicht den geschützten Text.

## Tests

Ein Paket kann Tests mitliefern: kleine Modelle mit den Objekten, die jede Regel finden muss, und denen, die sie nicht entscheiden kann. Wer das Paket erhält, führt sie mit `axioval test` aus und sieht, dass diese Engine so entscheidet wie die der Autorin oder des Autors. Eine Regel, die der Test nicht nennt, darf nichts finden.

Eine Regel, die gegen das Gelände, gegen Grundstücke und Baugebiete oder gegen das Gebaute misst, wird mit ihnen getestet (seit 0.3.0): Ein Test gibt `terrain` an, LandXML-Dateien, jede das ursprüngliche (`original`) oder das fertige Gelände (`finished`) mit seiner Genauigkeit, `zones`, Dateien mit Kontextzonen, und `pointClouds`, Scans mit ihrer Genauigkeit. Gelände und Scans liegen in den eigenen Koordinaten der Modelle.
