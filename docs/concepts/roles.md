# Roles and mappings

A rule says *load-bearing wall*. An IFC model states one by a class and a property,
another by a classification code, a file of an authoring tool by a category. If the
rule named any of these, it would check one kind of model only.

So three things are kept apart:

| | Says | Written by |
| --- | --- | --- |
| **Role** | what a load-bearing wall is | few, for all |
| **Mapping** | how a model states one | whoever knows a format, an office's or a project's convention |
| **Rule** | what must hold for one | whoever knows the requirement |

A new format needs a mapping. No rule changes.

`roles`, `mappings` and the selectors `role` and `objectKind` need format version 0.4.0.

## A role

A definition package declares roles. A role names no model schema. Its description
says what is one and what is not, well enough that two people decide alike.

??? example "Show two roles and a property"
    ```pkl
    roles {
      ["org.example:wall"] {
        name { default = "Wall" }
        objectKind = "physical"
      }
      ["org.example:bearing-wall"] {
        name { default = "Load-bearing wall" }
        kindOf { "org.example:wall" }
      }
    }
    properties {
      ["org.example:rating"] {
        name { default = "Fire rating" }
        valueKind = "string"
      }
    }
    ```

- **`kindOf`** names broader roles. Every load-bearing wall is a wall.
- **`objectKind`** says what kind of object it is, for measured values that are
  defined for doors or spaces only. It counts where the model leaves that open.
- **A property without `externalNames`** is read as a mapping states it.

A rule picks the objects of a role with the selector `role`.

??? example "Show a rule's applicability"
    ```pkl
    applicability = new Selectors.RoleSelector { role = "org.example:bearing-wall" }
    ```

## A neutral kind

Some rules mean every physical element: whatever stands in the way of a wheelchair, or
may clash with a duct. The selector `objectKind` picks the objects of a kind every
format has, finer kinds included, with neither a class nor a role.

??? example "Show a selector"
    ```pkl
    new Selectors.ObjectKindSelector { objectKind = "physical" }
    ```

The model tells the kind. Where its class leaves that open, a role of the object does. An
object whose kind neither tells is left undecided.

## A mapping

A mapping says for a type system which selector recognises a role and which
expression reads a property. It lies in a definition package of its own, with its own
object types and properties.

??? example "Show a mapping for IFC4"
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

- **It is supplied with the models**, never by a rule set. A rule set that names a
  package with mappings among its definitions is refused.
- **Mappings apply in the order given**: the format's, an office's, a project's. The
  last that states a role decides, together with those before it where it says
  `adds = true`.
- **It invents nothing.** What a model does not state stays absent. `certain` leaves
  an object undecided where a missing statement could change what it is.
- **`objects`** gives and denies roles to single objects by their GlobalId, for what no
  selector tells. A mapping for more than one project has none.

A role that no mapping states for a model leaves the rules naming it undecided there.
They never pass for want of a mapping.

Most models mark only what has a mark, so a mapping may read silence as no: without
`certain`, a wall that does not say that it bears load is not load-bearing. A model that
marks no wall at all says nothing, though. Where a rule on a role selects nothing in a
model, and some objects only because the model does not say, the rule is undecided there,
once.

## In a test

A package's test names in `mappings` what its models are read with. This is also how a
rule set recommends mappings. It never applies them itself.
