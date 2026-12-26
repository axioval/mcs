<div align="center">

# Axioval MCS

**Model Checking Specification for vendor-neutral, typed authoring and deterministic interchange.**

[![CI](https://github.com/axioval/mcs/actions/workflows/validate.yml/badge.svg)](https://github.com/axioval/mcs/actions/workflows/validate.yml)
[![Pages](https://github.com/axioval/mcs/actions/workflows/pages.yml/badge.svg)](https://axioval.github.io/mcs/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Sponsor](https://img.shields.io/badge/Sponsor-GeneralPawz-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/GeneralPawz)

[Documentation](https://axioval.github.io/mcs/) · [Worked DIN 276 example](https://axioval.github.io/mcs/tutorials/din-276-331/) · [Package contract](https://axioval.github.io/mcs/package-contract/) · [Roadmap](ROADMAP.md)

</div>

> [!NOTE]
> MCS is a **format**, not a checking engine. It states how rules for building
> models are written down and shared: as data, in one form that every tool reads
> alike. The engine that runs them is [axioval/engine](https://github.com/axioval/engine).

## What problem does this solve?

Validation requirements mix four concerns that should remain independently reusable:

| Layer | Question | Axioval construct |
| --- | --- | --- |
| Vocabulary | What does “load bearing” mean, and what type is it? | `PropertyDefinition` with `valueKind = "boolean"` |
| External binding | What is a verified concept called in another system? | `ExternalName` only from package-owned or otherwise authenticated identifiers; no free-form IFC template claims |
| Template | What operation can a checker perform? | `RuleDefinition` + typed parameters + stable `capability` |
| Instance | What must be true for which objects? | `RuleInstance` + selector + concrete parameter values |

That separation lets multiple rulesets share terminology and templates without
copying engine logic or tying the interchange format to one checker.

## From vocabulary to a real requirement

The instructional [`examples/din-276-331`](examples/din-276-331/) package models this requirement:

> Objects classified as DIN 276:2018-12 cost group 331 are walls, are load
> bearing, and are external.

Its selector scopes all three rules to objects carrying classification code `331`.
Its reusable vocabulary defines the IFC object type and both boolean properties.
One instance asserts `IfcWall`; two bind a boolean-property template to `true`.
This matters: scoping by `IfcWall` would hide a wrongly typed KG 331 object.

```pkl
["property"] = new Values.PropertyReferenceValue {
  property = "axioval:example.ifc.load-bearing"
  propertySet = "axioval:example.ifc.pset-wall-common"
}
["expected"] = new Values.BooleanValue { value = true }
```

> [!IMPORTANT]
> `propertySet` is an **optional exact-location qualifier**, not a parent folder
> and not part of a property's identity. Omit it to find the canonical property
> in any supported container. Supply it when being in that exact property set is
> itself part of the requirement.

The companion `IsExternal` rule intentionally omits `propertySet`:

```pkl
new Values.PropertyReferenceValue {
  property = "axioval:example.ifc.is-external"
}
```

This is still IFC-aware: an adapter traverses the IFC relationship through the
property set to reach the property. The rule simply declines to treat that
container's name as normative.

[Read the complete tutorial →](https://axioval.github.io/mcs/tutorials/din-276-331/)

## One definition of the format

```mermaid
graph LR
  C[contract/] --> P[Pkl modules]
  C --> R[reference pages]
  C --> E[engine]
  A[Pkl, JSON or an editor] --> D[documents in normal form]
  D -->|digest| D
  D --> M[.mcs archive]
  M --> E
```

`contract/` states the format as data, and everything else is written from it or
held to it. `conformance/` says case by case what a reader must accept and
refuse, with the digest of every valid document.

| Folder | Holds |
| --- | --- |
| [`contract/`](contract/) | the format: JSON Schemas and the registries of checks and measured values |
| [`conformance/`](conformance/) | packages and archives a reader must accept or refuse |
| [`schema/`](schema/) | the Pkl package `axioval.mcs`, written from the contract |
| [`examples/`](examples/) | small packages with tests; no production rules |
| [`scripts/`](scripts/) | the tool `mcs`: check, pack, verify |
| [`docs/`](docs/) | the website |

## Write a package

Depend on the Pkl package and pack the folder with the tool of the
[latest release](https://github.com/axioval/mcs/releases):

```pkl
dependencies {
  ["mcs"] { uri = "package://axioval.github.io/mcs/axioval.mcs@0.2.0" }
}
```

```bash
python3 mcs.pyz check my-rules              # structure, format version, digests
python3 mcs.pyz pack my-rules my-rules.mcs  # and what it means, and its tests
```

`pack` and `verify` need the engine's program `axioval`. The whole way is told in
[Make a bundle](https://axioval.github.io/mcs/authoring/).

<details>
<summary><strong>Work on this repository</strong></summary>

Install [Pkl 0.32.1](https://pkl-lang.org/) and run:

```bash
./scripts/check.sh
npx --yes markdownlint-cli2@0.18.1
uvx --with-requirements requirements-docs.txt mkdocs build --strict
```

With `axioval` on the `PATH`, or named by `AXIOVAL`, the gate also packs every
example, runs its tests and verifies it.

</details>

## Status

The contract is pre-1.0 and deliberately small. Current guarantees, planned
compatibility milestones, and unsupported capabilities are tracked in the
[roadmap](ROADMAP.md) and [changelog](CHANGELOG.md).

## Contributing and governance

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before proposing contract changes.
- Concrete production rulesets belong in independent repositories, not here.
- Axioval-owned and third-party packages receive identical registry treatment.
- Package-specific executable checking logic is never trusted or distributed.

## License

Copyright © Axioval contributors.

| Part | Licence |
| --- | --- |
| The format: schemas, examples and documentation | [Apache License 2.0](LICENSE) |
| The Python tools in `scripts/` and their tests | [GNU Affero General Public License v3.0 or later](scripts/LICENSE) |

Anyone may use, copy and build into their own products what makes up the format.
A rule package is its authors' own work; using the schemas puts no licence on it.
