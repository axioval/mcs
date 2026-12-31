# Make a bundle

A bundle keeps names, checks and version together so that another team can
review and use them. This guide goes from an empty folder to a tested archive.

!!! tip "New to Axioval?"
    Read the [four parts](guide/building-blocks.md) and the
    [wall example](tutorials/din-276-331.md) first.

You need three programs:

- [Pkl](https://pkl-lang.org/), to evaluate what you write;
- the engine `axioval`, to check what it means;
- `mcs.pyz` from the
  [latest release](https://github.com/axioval/mcs/releases), which needs
  Python 3.11 or newer.

You can also write the documents as JSON, and then need no Pkl.

## 1. Create the folder

??? example "Show the folder"
    ```text
    my-rules/
    ├── axioval.json        which files are the documents
    ├── PklProject          the Pkl packages you use
    ├── definitions.pkl     names and templates
    ├── ruleset.pkl         the rules
    ├── LICENSE
    └── tests/
        ├── walls.pkl       what the rules must find
        └── models/walls.ifc
    ```

??? example "Show axioval.json"
    ```json
    {
      "$schema": "https://axioval.github.io/mcs/contract/0.2.0/manifest.schema.json",
      "manifestVersion": "0.2.0",
      "ruleset": "ruleset.pkl",
      "definitions": ["definitions.pkl"]
    }
    ```

??? example "Show PklProject"
    ```pkl
    amends "pkl:Project"

    dependencies {
      ["mcs"] { uri = "package://axioval.github.io/mcs/axioval.mcs@0.4.0" }
      ["ifc"] { uri = "package://openbimrs.github.io/pkl/openbim.ifc@0.2.1" }
    }
    ```

Run `pkl project resolve` once. It writes the checksum of every package to
`PklProject.deps.json`; commit that file too.

## 2. Choose stable ids

Packages, properties and templates have ids with a scheme, such as
`org.example:property.fire-rating` or an `https:` address you own. Labels
change and get translated; ids stay.

## 3. Name things before you write rules

`definitions.pkl` amends `@mcs/Definitions.pkl`. It names the object types and
properties your rules talk about, and what the model schemas call them. A
property belongs to no property set; see
[When property location matters](concepts/property-addressing.md).

??? example "Show definitions"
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

An entry takes its `id` from its key.

## 4. Choose a check and make it a template

A template names a check an engine has, and the parameters rules may set. The
[list of checks](reference/checks.md) says what each does. When no check fits,
write the requirement as an [expression](expressions.md).

A template can fix a parameter with `` `fixed` = true ``. Rules then cannot
change it, and everyone who uses the template checks the same thing.

A fixed requirement can still leave to the rule what it asks about. In an
expression, `@name` stands for a parameter of the template: in place of a
property for the one a `propertyReference` names, in place of an object type for
what a `selector` selects, as a step of a path for the steps of a `stringList`,
and in a `zone` for the text a `string` states. This needs format version 0.3.0.

??? example "Show such a template"
    ```pkl
    ["example.served-load"] {
      name { default = "The load served stays below a limit" }
      capability = "axioval:capability.expression"
      parameters {
        ["served"] { name { default = "Objects served" }; kind = "selector" }
        ["load"] { name { default = "Load" }; kind = "propertyReference" }
        ["limit"] { name { default = "Limit" }; kind = "quantity" }
        ["requirement"] {
          name { default = "Requirement" }
          kind = "expression"
          `fixed` = true
          defaultValue = new Values.ExpressionValue {
            value = new Expressions.CompareExpression {
              operator = "lessThanOrEquals"
              left = new Expressions.AggregateExpression {
                `function` = "sum"
                over = new Expressions.SelectorSource {
                  selector = new Selectors.EntityTypeSelector { objectType = "@served" }
                }
                value = new Expressions.PropertyExpression { property = "@load" }
              }
              right = new Expressions.ParameterExpression { name = "limit" }
            }
          }
        }
      }
    }
    ```

## 5. Write the rules

`ruleset.pkl` amends `@mcs/RuleSets.pkl`, names the definition packages it uses
and states the rules.

!!! example "Scope versus assertion"
    To require every object of cost group 331 to be a wall, select by the cost
    group and require the wall. Selecting only walls would hide the objects that
    are modelled wrongly.

## 6. Test them

A test is a small model and the objects each rule must find. It is the shortest
way to show what a rule means, and it runs again with every engine.

??? example "Show a test"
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

Give every rule one object it must find and one it must not.

## 7. Pack it

??? example "Check the folder, write the archive, verify it"
    ```bash
    python3 mcs.pyz check my-rules
    python3 mcs.pyz pack my-rules my-rules.mcs
    python3 mcs.pyz verify my-rules.mcs
    ```

If a document uses something its `schemaVersion` does not have, `check` says
what and which version it needs.

## Share templates

A folder without a rule set is a library: leave `ruleset` out of `axioval.json`.
Others use it without copying it by pinning its version and digest, which
`check` prints. [`examples/template-library`](https://github.com/axioval/mcs/tree/main/examples/template-library)
and [`examples/installed-library`](https://github.com/axioval/mcs/tree/main/examples/installed-library)
show both sides.

## Publication checklist

- [ ] the package states its licence and where its rules come from;
- [ ] it holds no secrets, and no model you may not share;
- [ ] every rule has a test with an object it finds and one it does not;
- [ ] a property set is named only where the exact place matters;
- [ ] the version is new whenever a digest is;
- [ ] `verify` passes on the archive you publish;
- [ ] the archive is published under an address that never changes its content.
