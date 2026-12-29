# Primitives, composites, rules

A rule is built in steps, much as matter is: particles make atoms, and atoms
make molecules.

| Term | Also called | What it is | In the picture |
| --- | --- | --- | --- |
| **Primitive** | building block | The smallest part a rule is composed of: it reads, measures, picks or combines, and judges nothing by itself | particle |
| **Composite** | capability | A reusable check with typed parameters, built into an engine or published in a package | atom |
| **Rule template** | `RuleDefinition` | A composite with its parameters named and explained, the values left open | a formula |
| **Rule** | `RuleInstance` | A template with its values and the objects it applies to | molecule |
| **Ruleset** | rulebook | Rules that belong together, shared as a package | material |

*Primitive* and *building block* mean the same in this documentation, and so do
*composite* and *capability*. The format keeps the field name `capability`.

## Where they are listed

- **Primitives:** [measured values](../reference/measured.md),
  [member lists](../reference/members.md), the
  [kinds of expression](../expressions.md#the-building-blocks), selectors and
  relationships.
- **Composites:** [checks](../reference/checks.md).

An engine implements the primitives and the composites listed there. A package
names them and never brings program code of its own.

## From composites to a rule

A template names exactly one composite. The composite `expression` is open: its
`requirement` can be any composition of primitives. A template that fixes this
requirement is a composite too, and one that needs no new engine.

An `expression` rule can also read how other rules of its ruleset judged the
same object. That is how one rule rests on several composites.
