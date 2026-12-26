# The format, part by part

Everything a rule set, a definition package or a test can say. This page is
written from
[`contract/mcs.schema.json`](https://github.com/axioval/mcs/blob/main/contract/mcs.schema.json),
which the Pkl modules follow too: `RuleInstance` is `RuleSets.RuleInstance`, and
the selector `entityType` is `Selectors.EntityTypeSelector`. If you want to
write a check rather than look one up, start with [Make a bundle](../authoring.md).

A member that is left out takes its default. One without a default that is
marked optional may also be `null`, which says the same as leaving it out.

## Rule sets

<!-- reference: RuleSets -->

## Definitions

<!-- reference: Definitions -->

## Selectors

<!-- reference: Selectors -->

## Expressions

How they are put together is told in [Compute with expressions](../expressions.md).

<!-- reference: Expressions -->

## Values

<!-- reference: Values -->

## Tests

<!-- reference: Tests -->

## Sources and citations

<!-- reference: Citations -->

## Texts and identifiers

<!-- reference: Types -->
