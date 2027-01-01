# Rollen und Zuordnungen

Eine Regel sagt *tragende Wand*. Ein IFC-Modell gibt sie durch eine Klasse und eine
Eigenschaft an, ein anderes durch einen Klassifikationscode, die Datei eines
Autorenprogramms durch eine Kategorie. Würde die Regel eines davon nennen, prüfte sie
nur eine Art von Modellen.

Darum bleiben drei Dinge getrennt:

| | Sagt | Geschrieben von |
| --- | --- | --- |
| **Rolle** | was eine tragende Wand ist | wenigen, für alle |
| **Zuordnung** | wie ein Modell sie angibt | wer ein Format oder die Gewohnheiten eines Büros oder Projekts kennt |
| **Regel** | was für sie gelten muss | wer die Anforderung kennt |

Ein neues Format braucht eine Zuordnung. Keine Regel ändert sich.

`roles`, `mappings` und die Selektoren `role` und `objectKind` brauchen die Formatversion 0.4.0.

## Eine Rolle

Ein Definitionspaket deklariert Rollen. Eine Rolle nennt kein Modellschema. Ihre
Beschreibung sagt so genau, was dazugehört und was nicht, dass zwei Menschen gleich
entscheiden.

??? example "Zwei Rollen und eine Eigenschaft anzeigen"
    ```pkl
    roles {
      ["org.example:wall"] {
        name { default = "Wand" }
        objectKind = "physical"
      }
      ["org.example:bearing-wall"] {
        name { default = "Tragende Wand" }
        kindOf { "org.example:wall" }
      }
    }
    properties {
      ["org.example:rating"] {
        name { default = "Feuerwiderstand" }
        valueKind = "string"
      }
    }
    ```

- **`kindOf`** nennt weitere Rollen. Jede tragende Wand ist eine Wand.
- **`objectKind`** sagt, welche Art von Objekt es ist, für Messwerte, die nur für Türen
  oder Räume definiert sind. Es zählt, wo das Modell das offen lässt.
- **Eine Eigenschaft ohne `externalNames`** wird so gelesen, wie eine Zuordnung sie
  angibt.

Eine Regel wählt die Objekte einer Rolle mit dem Selektor `role`.

??? example "Den Geltungsbereich einer Regel anzeigen"
    ```pkl
    applicability = new Selectors.RoleSelector { role = "org.example:bearing-wall" }
    ```

## Eine neutrale Art

Manche Regeln meinen jedes Bauteil: was einem Rollstuhl im Weg steht oder mit einem Kanal
kollidieren kann. Der Selektor `objectKind` wählt die Objekte einer Art, die jedes Format
kennt, einschließlich feinerer Arten, ohne eine Klasse oder eine Rolle zu nennen.

??? example "Selektor anzeigen"
    ```pkl
    new Selectors.ObjectKindSelector { objectKind = "physical" }
    ```

Das Modell nennt die Art. Wo seine Klasse sie offen lässt, tut es eine Rolle des Objekts.
Ein Objekt, dessen Art keines von beiden nennt, bleibt unentschieden.

## Eine Zuordnung

Eine Zuordnung sagt für ein Typsystem, welcher Selektor eine Rolle erkennt und welcher
Ausdruck eine Eigenschaft liest. Sie liegt in einem eigenen Definitionspaket mit
eigenen Objekttypen und Eigenschaften.

??? example "Eine Zuordnung für IFC4 anzeigen"
    ```pkl
    mappings {
      new {
        typeSystems { "https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4" }
        roles {
          ["org.example:wall"] {
            selector = new Selectors.EntityTypeSelector { objectType = "org.example:ifc.wall" }
          }
          ["org.example:bearing-wall"] {
            selector = new Selectors.CertainSelector {
              operand = new Selectors.AllOfSelector {
                operands {
                  new Selectors.RoleSelector { role = "org.example:wall" }
                  new Selectors.PropertySelector {
                    property = "org.example:ifc.load-bearing"
                    propertySet = "org.example:ifc.wall-common"
                    operator = "equals"
                    value = new Values.BooleanValue { value = true }
                  }
                }
              }
            }
          }
        }
        properties {
          ["org.example:rating"] {
            expression = new Expressions.PropertyExpression {
              property = "org.example:ifc.fire-rating"
              propertySet = "org.example:ifc.wall-common"
            }
          }
        }
      }
    }
    ```

- **Sie wird mit den Modellen geliefert**, nie von einem Regelsatz. Ein Regelsatz, der
  ein Paket mit Zuordnungen unter seinen Definitionen nennt, wird abgelehnt.
- **Zuordnungen gelten in der angegebenen Reihenfolge**: die des Formats, die eines
  Büros, die eines Projekts. Die letzte, die eine Rolle angibt, entscheidet, zusammen
  mit denen davor, wo sie `adds = true` sagt.
- **Sie erfindet nichts.** Was ein Modell nicht angibt, fehlt weiterhin. `certain` lässt
  ein Objekt unentschieden, wo eine fehlende Angabe ändern könnte, was es ist.
- **`objects`** gibt und verweigert einzelnen Objekten Rollen nach ihrer GlobalId, für
  das, was kein Selektor erkennt. Eine Zuordnung für mehrere Projekte hat keine.

Eine Rolle, die keine Zuordnung für ein Modell angibt, lässt die Regeln, die sie
nennen, dort unentschieden. Sie bestehen nie, nur weil eine Zuordnung fehlt.

Die meisten Modelle kennzeichnen nur, was ein Kennzeichen hat. Eine Zuordnung darf
Schweigen deshalb als Nein lesen: Ohne `certain` ist eine Wand, die nicht angibt, ob sie
trägt, nicht tragend. Ein Modell, das gar keine Wand kennzeichnet, sagt dagegen nichts
aus. Wählt eine Regel zu einer Rolle in einem Modell nichts aus, und einige Objekte nur
deshalb nicht, weil das Modell nichts dazu angibt, so bleibt sie dort unentschieden,
einmal.

## In einem Test

Der Test eines Pakets nennt in `mappings`, womit seine Modelle gelesen werden. So
empfiehlt ein Regelsatz auch Zuordnungen. Er wendet sie nie selbst an.
