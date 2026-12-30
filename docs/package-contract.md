# Safe package acceptance

A rule package decides whether a building passes a check, so a reader has to
know that it says what its authors wrote, and that every tool reads it alike.
This page is the contract between the two. A package owned by Axioval gets no
extra permissions or trust.

<div class="diagram-frame" markdown>

![A package is inspected, opened safely, checked completely, and handed to a compatible tool](assets/images/trust-path.svg)

</div>

## The format is data

The format is stated once, in [`contract/`](https://github.com/axioval/mcs/tree/main/contract),
and everything else follows from it: the Pkl modules, the
[reference pages](reference/schema.md) and what an engine enforces.

| File | States |
| --- | --- |
| `mcs.schema.json` | the documents: rule set, definition package, test |
| `checks.json` | the checks a definition may name, with their parameters |
| `measured.json` | the values and member lists an engine measures |
| `relationships.json` | the relationships a path may take beside a model schema's own |
| `manifest.schema.json` | the manifest of a package folder |
| `archive.schema.json` | the metadata of an `.mcs` archive |
| `measurements.schema.json` | a file of [measurements you supply](concepts/supplied-measurements.md) |

The schemas are JSON Schema 2020-12 with a few annotations: `x-since` is the
format version that brought a part, `x-keyed-by` the member a map is keyed by,
`x-unique-by` the member no two entries of a list share, `x-references-since` the
version since when a parameter of a measured value takes `@name`,
`x-parameter-references`
the members that may name a parameter of the rule as `@name` (`zone.value` the
member `value` of a node of the kind `zone`), and `x-reserved-sets` the reserved
property sets that came with a later version. Every version is published under
`https://axioval.github.io/mcs/contract/<version>/`.

In `measured.json` the `unit` of a parameter is the unit its number is in: `m`,
`m2`, `m3` or `deg`. Show it beside the value; a parameter without one, such as a
share, is a plain number.

## Versions

A document states in `schemaVersion` the **lowest** format version it needs. A
document that uses nothing new keeps stating the old version, and tools of that
version keep reading it.

- A reader reads every version up to its own.
- It refuses a later one by its version, before it looks at anything else, and
  says which version is needed.
- It refuses a document that uses more than the version it states, since a tool
  of that version could not read it.

## Normal form and digest

Two files can say the same thing in different ways: with a default written out
or left out, or with their members in another order. The **normal form** of a
document leaves out every member that is `null` or equals its default, and is
written as [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785) JSON. Its
**digest** is `sha256:` and the SHA-256 of those bytes.

The digest names what a document says. Reformatting a file does not change it;
changing a word does.

??? example "Print the digest of a document or a package folder"
    ```bash
    python3 mcs.pyz check my-rules
    ```

## Definition packages

A rule set names every definition package its rules use, in one of two ways:

- **By id**, for a package it carries, or that is given beside it.
- **Pinned**, by id, version and digest. The rule set then checks the same thing
  wherever it runs, and refuses any other content, also under the same version.

An archive carries or pins every package its rule set uses. What it carries, the
rule set names. Rule sets checked in one run may not use different versions of
one package, and a reader never picks one of several by itself.

??? example "Show a pinned library"
    ```pkl
    definitionPackages {
      new RuleSets.PinnedDefinitions {
        id = "org.example:library"
        version = "2.1.0"
        digest = "sha256:259dd9759d0ea96931b393adc2a44f2c254739e44b0bad76051821b4459d3e25"
      }
    }
    ```

## What a reader must refuse

The [conformance cases](https://github.com/axioval/mcs/tree/main/conformance)
say it package by package, and each names what refuses it:

| Level | What it needs | Example |
| --- | --- | --- |
| `structure` | the schema | a missing member, a version that is too low |
| `names` | the registries | a measured value that does not exist |
| `meaning` | an engine | a number compared with text, an unknown property |
| `archive` | the file itself | bytes after the end, a file nobody names |

Every valid case states its digests, so a second implementation can show that it
reads the same documents. Whatever a reader cannot decide it refuses. It never
guesses, and never leaves a part out silently.

## Data, never code

- A definition names a `capability`, a check an engine already has. A package
  never brings its own.
- Expressions are finite trees without loops or functions; see
  [Compute with expressions](expressions.md).
- Images explain a rule and are never read by a check. An SVG with scripts,
  handlers, styles or links is refused.
- Table files are read as data. Their SHA-256 is stated in the document.
- Pkl is evaluated without access to files, the environment or addresses other
  than those of its pinned packages.

## Sources and citations

Sources and citations tell where a rule comes from. They never change what is
selected, found or reported, and claim no legal force. Store the place in a
source, not the copyrighted text.

## Tests

A package can carry tests: small models with the objects each rule must find and
those it cannot decide. Whoever receives the package runs them with
`axioval test` and sees that this engine decides it as its author's did. A rule
the test does not name must find nothing.

A rule that measures against the ground, against plots and zoning areas or against
what was built is tested with them (since 0.3.0): a test states `terrain`, LandXML
files, each the `original` or the `finished` ground with its accuracy, `zones`,
files of context zones, and `pointClouds`, scans with their accuracy. Terrain and
scans are in the models' own coordinates.
