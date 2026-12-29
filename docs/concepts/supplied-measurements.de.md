# Selbst gelieferte Messungen

Eine Engine misst, was unter [Messwerte](../reference/measured.md) steht. Manches
kann sie nicht: wie lange die Sonne ein Fenster erreicht, wie laut ein Raum ist,
was eine Simulation ergibt. Ein Paket kann eine solche Messung deklarieren, und wer
prüft, liefert ihre Ergebnisse als Datei, die ein anderes Programm berechnet hat.

- **Das Paket deklariert sie.** Die Deklaration in `measurements` sagt, was
  gemessen wird, in welcher Dimension, für welche Objekte und mit welchen
  Argumenten. Sie sagt nie, wie, und bringt kein Programm mit.
- **Die Ergebnisse kommen von dir.** Sie liegen als Datei neben dem Modell, nie in
  einem Paket. Eine Engine startet kein Programm, sie liest die Datei.
- **Eine Regel liest sie** als Eigenschaft der reservierten Menge
  `axioval:supplied`, benannt nach der ID der Messung.

`measurements` und `axioval:supplied` brauchen die Formatversion 0.3.0.

??? example "Eine deklarierte Messung anzeigen"
    ```pkl
    measurements {
      ["org.example:sunlight-hours"] {
        name { default = "Hours of sunlight on 17 January" }
        dimension = "time"
        definedFor = new Selectors.EntityTypeSelector {
          objectType = "org.example:window"
        }
        arguments {
          ["day"] = new Values.StringValue { value = "01-17" }
        }
      }
    }
    ```

??? example "Die Anforderung einer Regel anzeigen, die sie liest"
    ```pkl
    new Expressions.CompareExpression {
      operator = "greaterThanOrEquals"
      left = new Expressions.PropertyExpression {
        propertySet = "axioval:supplied"
        property = "org.example:sunlight-hours"
      }
      right = new Expressions.LiteralExpression {
        value = new Values.QuantityValue { value = 1.0; unit = "h" }
      }
    }
    ```

## Die Ergebnisdatei

Eine Ergebnisdatei ist JSON. Sie nennt die Messung, das Programm, das sie berechnet
hat, den Tag und die Modelle, an denen sie berechnet wurde, und gibt dann ein
Ergebnis je Objekt an, nach seiner GlobalId:

| Ergebnis | Bedeutet |
| --- | --- |
| `{"value": 3.5}` | den Wert |
| `{"lower": 0.8, "upper": 1.1}` | ein Intervall, das den Wert sicher enthält |
| `{"notMeasured": "…"}` | das Programm konnte das Objekt nicht messen, und warum |

??? example "Eine Ergebnisdatei anzeigen"
    ```json
    {
      "format": "axioval.measurements",
      "formatVersion": "0.1.0",
      "measurement": "org.example:sunlight-hours",
      "arguments": {"day": {"type": "string", "value": "01-17"}},
      "computedBy": {"name": "sunpath", "version": "2.3.0"},
      "date": "2027-01-04",
      "models": ["sha256:9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"],
      "unit": "h",
      "results": {
        "2O2Fr$t4X7Zf8NOew3FLOH": {"value": 3.5},
        "1hOSvn6df7F8_7GcBWlRGQ": {"lower": 0.8, "upper": 1.1},
        "3cUkl32yn9qRSPvBJVyWYp": {"notMeasured": "das Fenster hat keine Öffnung in seiner Wand"}
      }
    }
    ```

[`measurements.schema.json`](https://github.com/axioval/mcs/blob/main/contract/measurements.schema.json)
beschreibt die Datei vollständig. Sie hat mit `formatVersion` eine eigene Version.

## Wann eine Regel offen bleibt

Nichts wird je ergänzt. Ein Objekt wird nicht ausgewertet, und der Bericht nennt den
Grund, wenn

- keine Datei geliefert wurde oder keine ein Ergebnis für das Objekt angibt;
- das Programm es nicht messen konnte;
- die Ergebnisse an einem anderen Stand des Modells oder mit anderen Argumenten
  berechnet wurden als deklariert;
- die Messung für das Objekt nicht definiert ist; oder
- der Grenzwert in seinem Intervall liegt.

Eine Datei in einer Einheit einer anderen Dimension als deklariert wird abgelehnt,
bevor etwas geprüft wird.

!!! warning "Ein geliefertes Ergebnis ist so gut wie sein Programm"
    Die Engine steht für die Datei ein, die sie gelesen hat, nicht für das Programm
    dahinter. Ein gelieferter Wert gilt nie als exakt, und jeder Befund nennt das
    Programm und die Datei. So lässt er sich in jedem Bericht von dem unterscheiden,
    was die Engine selbst gemessen hat.
