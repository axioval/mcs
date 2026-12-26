# When property location matters

The same fact can appear in different places in a building model. Sometimes a
requirement only cares about the fact. Sometimes it also requires one exact
place. Axioval supports both choices.

Think of it like asking for a book:

- **Any shelf is fine:** find this book wherever the library stores it.
- **One shelf is required:** find this book in the reference section.

In technical terms, Axioval separates **property identity** from **container
qualification**. Property sets are real relationship objects in IFC, but their
names do not need to become the universal identity of a property.

## Canonical property identity

A vocabulary defines the property once:

??? example "Show the property definition"
    ```pkl
    ["axioval:example.ifc.load-bearing"] {
      name { default = "Load bearing" }
      valueKind = "boolean"
      externalNames { ifc.name(ifc4x3.release, "LoadBearing") }
    }
    ```

The definition is not nested in a property set. Its stable ID can be reused by
selectors, templates, and instances. Its external names say what each release of
a model schema calls it; a property is found only in models of a release it is
mapped to.

## Loose reference: property matters, container does not

??? example "Show the loose reference"
    ```pkl
    new Values.PropertyReferenceValue {
      property = "axioval:example.ifc.is-external"
    }
    ```

A tool resolves the property by its external name and follows the model's own
relationships. The property may be found in any supported
container.

Implementations must define deterministic conflict behavior. If the same
canonical property resolves more than once with incompatible values, they should
return a conflict. They must not choose one silently.

## Strict reference: membership is part of the requirement

??? example "Show the strict reference"
    ```pkl
    new Values.PropertyReferenceValue {
      property = "axioval:example.ifc.load-bearing"
      propertySet = "axioval:example.ifc.pset-wall-common"
    }
    ```

Now both facts count:

1. the property concept is `axioval:example.ifc.load-bearing`; and
2. it is held by the property set
   `axioval:example.ifc.pset-wall-common`.

A matching property in another set is not sufficient.

=== "Use a loose reference when"

    - the requirement is about semantic information, not authoring layout;
    - exporters legitimately place equivalent properties in different sets; or
    - a project mapping layer already canonicalizes sources.

=== "Use a strict reference when"

    - project vocabulary mandates one exact property container;
    - interoperability depends on exact container placement; or
    - the check is specifically auditing schema conformance.

## Container-agnostic resolution is still fail-closed

When `propertySet` is omitted, an adapter must:

1. resolve the property for the schema of the model;
2. collect occurrences across supported property containers;
3. report missing when no occurrence exists;
4. converge type-correct occurrences only when their semantic values agree; and
5. report conflicting or invalid when values disagree or cannot be typed.

It must never accept the first same-named property it happens to encounter.

## IFC relationship context

In IFC, an object is related to property definitions through
[`IfcRelDefinesByProperties`](https://ifc43-docs.standards.buildingsmart.org/IFC/RELEASE/IFC4x3/HTML/lexical/IfcRelDefinesByProperties.htm),
and a property set groups named properties. Axioval does not erase that
relationship. It lets each requirement decide whether the **container identity**
is significant.

The official IFC 4.3.2
[`Pset_WallCommon`](https://ifc43-docs.standards.buildingsmart.org/IFC/RELEASE/IFC4x3/HTML/lexical/Pset_WallCommon.htm)
documentation lists both `LoadBearing` and `IsExternal` as boolean single-value
properties. `openbim.ifc` lists no properties yet, so a name such as
`LoadBearing` is written by hand and not checked against the schema.
