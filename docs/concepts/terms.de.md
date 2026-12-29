# Primitive, Komposite, Regeln

Eine Regel entsteht in Stufen, ähnlich wie Materie: Aus Teilchen werden Atome,
aus Atomen Moleküle.

| Begriff | Auch genannt | Was es ist | Im Bild |
| --- | --- | --- | --- |
| **Primitiv** | Baustein | Der kleinste Teil, aus dem eine Regel besteht: Es liest, misst, wählt aus oder verknüpft und bewertet selbst nichts | Teilchen |
| **Komposit** | Capability | Eine wiederverwendbare Prüfung mit typisierten Parametern, in einer Engine eingebaut oder als Paket veröffentlicht | Atom |
| **Regelvorlage** | `RuleDefinition` | Ein Komposit mit benannten und erklärten Parametern, deren Werte noch offen sind | Formel |
| **Regel** | `RuleInstance` | Eine Vorlage mit ihren Werten und den Objekten, für die sie gilt | Molekül |
| **Regelsatz** | Regelwerk | Zusammengehörige Regeln, als Paket geteilt | Material |

*Primitiv* und *Baustein* bedeuten in dieser Dokumentation dasselbe, ebenso
*Komposit* und *Capability*. Im Format heißt das Feld weiterhin `capability`.

## Wo sie aufgeführt sind

- **Primitive:** [Messwerte](../reference/measured.md),
  [Elementlisten](../reference/members.md), die
  [Arten von Ausdrücken](../expressions.md#die-bausteine), Selektoren und
  Beziehungen.
- **Komposite:** [Prüfungen](../reference/checks.md).

Die Primitive und die dort aufgeführten Komposite bringt die Engine mit. Ein Paket
nennt sie nur und enthält nie eigenen Programmcode.

## Von Kompositen zur Regel

Eine Vorlage nennt genau ein Komposit. Das Komposit `expression` ist offen: Sein
`requirement` kann jede Zusammensetzung von Primitiven sein. Eine Vorlage, die
dieses `requirement` festlegt, ist ebenfalls ein Komposit, und zwar eines, für das
keine neue Engine nötig ist.

Eine `expression`-Regel kann außerdem lesen, wie andere Regeln ihres Regelsatzes
dasselbe Objekt bewertet haben. So stützt sich eine Regel auf mehrere Komposite.
