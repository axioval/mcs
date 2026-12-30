# Ein Paket erstellen

Ein Paket hält Namen, Prüfungen und Version zusammen, damit ein anderes Team sie begutachten und verwenden kann. Diese Anleitung führt vom leeren Ordner zum getesteten Archiv.

!!! tip "Neu bei Axioval?"
    Lesen Sie zuerst die [vier Teile](guide/building-blocks.md) und das [Wandbeispiel](tutorials/din-276-331.md).

Sie brauchen drei Programme:

- [Pkl](https://pkl-lang.org/), um auszuwerten, was Sie schreiben;
- die Engine `axioval`, um zu prüfen, was es bedeutet;
- `mcs.pyz` aus der [neuesten Veröffentlichung](https://github.com/axioval/mcs/releases), das Python 3.11 oder neuer braucht.

Sie können die Dokumente auch als JSON schreiben und brauchen dann kein Pkl.

## 1. Den Ordner anlegen

??? example "Den Ordner zeigen"
    ```text
    my-rules/
    ├── axioval.json        welche Dateien die Dokumente sind
    ├── PklProject          die verwendeten Pkl-Pakete
    ├── definitions.pkl     Namen und Vorlagen
    ├── ruleset.pkl         die Regeln
    ├── LICENSE
    └── tests/
        ├── walls.pkl       was die Regeln finden müssen
        └── models/walls.ifc
    ```

??? example "axioval.json zeigen"
    ```json
    {
      "$schema": "https://axioval.github.io/mcs/contract/0.2.0/manifest.schema.json",
      "manifestVersion": "0.2.0",
      "ruleset": "ruleset.pkl",
      "definitions": ["definitions.pkl"]
    }
    ```

??? example "PklProject zeigen"
    ```pkl
    amends "pkl:Project"

    dependencies {
      ["mcs"] { uri = "package://axioval.github.io/mcs/axioval.mcs@0.3.0" }
      ["ifc"] { uri = "package://openbimrs.github.io/pkl/openbim.ifc@0.2.1" }
    }
    ```

Führen Sie einmal `pkl project resolve` aus. Es schreibt die Prüfsumme jedes Pakets nach `PklProject.deps.json`; nehmen Sie auch diese Datei in die Versionsverwaltung auf.

## 2. Feste Ids wählen

Pakete, Eigenschaften und Vorlagen haben Ids mit einem Schema, etwa `org.example:property.fire-rating` oder eine eigene `https:`-Adresse. Bezeichnungen ändern sich und werden übersetzt; Ids bleiben.

## 3. Erst benennen, dann Regeln schreiben

`definitions.pkl` ergänzt `@mcs/Definitions.pkl`. Es benennt die Objekttypen und Eigenschaften, von denen Ihre Regeln sprechen, und wie die Modellschemas sie nennen. Eine Eigenschaft gehört zu keinem Eigenschaftssatz; siehe [Wenn der Ablageort wichtig ist](concepts/property-addressing.md).

??? example "Definitionen zeigen"
    ```pkl
    amends "@mcs/Definitions.pkl"

    import "@ifc/versions/Ifc4x3.pkl" as ifc4x3
    import "@mcs/adapters/Ifc.pkl" as ifc

    package {
      id = "org.example:terms"
      name { default = "Terms" }
      version = "1.0.0"
    }

    objectTypes {
      ["org.example:wall"] {
        name { default = "Wall"; translations { ["de"] = "Wand" } }
        externalNames { ifc.entityExternalName(ifc4x3.entity("IfcWall")) }
      }
    }

    properties {
      ["org.example:fire-rating"] {
        name { default = "Fire rating" }
        valueKind = "string"
        externalNames { ifc.name(ifc4x3.release, "FireRating") }
      }
    }
    ```

Ein Eintrag übernimmt seine `id` aus seinem Schlüssel.

## 4. Eine Prüfung wählen und zur Vorlage machen

Eine Vorlage nennt eine Prüfung, die eine Engine hat, und die Parameter, die Regeln setzen dürfen. Die [Liste der Prüfungen](reference/checks.md) sagt, was jede tut. Passt keine, schreiben Sie die Anforderung als [Ausdruck](expressions.md).

Eine Vorlage kann einen Parameter mit `` `fixed` = true `` festlegen. Regeln können ihn dann nicht ändern, und alle, die die Vorlage verwenden, prüfen dasselbe.

Eine festgelegte Anforderung kann der Regel trotzdem überlassen, wonach sie fragt. In einem Ausdruck steht `@name` für einen Parameter der Vorlage: anstelle einer Eigenschaft für die, die ein `propertyReference` nennt, anstelle eines Objekttyps für das, was ein `selector` auswählt, als Schritt eines Pfads für die Schritte einer `stringList` und in einer `zone` für den Text, den ein `string` angibt. Das braucht die Formatversion 0.3.0. Die [englische Seite](https://axioval.github.io/mcs/authoring/) zeigt ein Beispiel.

## 5. Die Regeln schreiben

`ruleset.pkl` ergänzt `@mcs/RuleSets.pkl`, nennt die verwendeten Definitionspakete und gibt die Regeln an.

!!! example "Auswahl und Forderung"
    Soll jedes Objekt der Kostengruppe 331 eine Wand sein, wählen Sie nach der Kostengruppe aus und fordern die Wand. Wer nur Wände auswählt, übersieht die falsch modellierten Objekte.

## 6. Sie testen

Ein Test ist ein kleines Modell und die Objekte, die jede Regel finden muss. Kürzer lässt sich nicht zeigen, was eine Regel bedeutet, und er läuft mit jeder Engine erneut.

??? example "Einen Test zeigen"
    ```pkl
    amends "@mcs/Tests.pkl"

    id = "walls"
    name { default = "Walls with and without a fire rating" }
    models { new { path = "models/walls.ifc" } }
    expect {
      ["fire-rating-stated"] {
        failed { "27aALoog3H0iktoj3BTqQr" }  // the GlobalId
      }
    }
    ```

Geben Sie jeder Regel ein Objekt, das sie finden muss, und eines, das sie nicht finden darf.

## 7. Es packen

??? example "Den Ordner prüfen, das Archiv schreiben, es bestätigen"
    ```bash
    python3 mcs.pyz check my-rules
    python3 mcs.pyz pack my-rules my-rules.mcs
    python3 mcs.pyz verify my-rules.mcs
    ```

Verwendet ein Dokument etwas, das es in seiner `schemaVersion` nicht gibt, sagt `check`, was es ist und welche Version es braucht.

## Vorlagen teilen

Ein Ordner ohne Regelsatz ist eine Bibliothek: Lassen Sie `ruleset` in `axioval.json` weg. Andere verwenden sie, ohne sie zu kopieren, indem sie Version und Digest festlegen, die `check` ausgibt. [`examples/template-library`](https://github.com/axioval/mcs/tree/main/examples/template-library) und [`examples/installed-library`](https://github.com/axioval/mcs/tree/main/examples/installed-library) zeigen beide Seiten.

## Prüfliste zur Veröffentlichung

- [ ] das Paket nennt seine Lizenz und woher seine Regeln stammen;
- [ ] es enthält keine Geheimnisse und kein Modell, das nicht geteilt werden darf;
- [ ] jede Regel hat einen Test mit einem Objekt, das sie findet, und einem, das sie nicht findet;
- [ ] ein Eigenschaftssatz ist nur genannt, wo es auf den genauen Ort ankommt;
- [ ] die Version ist neu, sobald ein Digest es ist;
- [ ] `verify` gelingt mit dem Archiv, das veröffentlicht wird;
- [ ] das Archiv steht unter einer Adresse, deren Inhalt sich nie ändert.
