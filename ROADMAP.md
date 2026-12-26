# Roadmap

Axioval aims to make validation requirements portable without making packages
executable or privileging one vendor, model format, or repository owner.

This roadmap describes intent, not a compatibility guarantee. Milestone contents
may move as conformance tests expose missing foundations.

## Now: one format, stated once (`0.2.x`)

- [x] The format as data: a contract every other part is written from.
- [x] A conformance suite with accepted and refused packages and archives.
- [x] Format versions, a normal form and digests.
- [x] Definition packages pinned by version and content.
- [x] The schemas as a versioned Pkl package, and archives that need no Pkl.
- [x] Tests a package carries.
- [ ] A library of templates for every check, and rulebooks that use it.

## Then: exchange and discovery (`0.3.x`)

- An index of published packages in `axioval/registry`, by id, version and digest.
- An exchange format for results and diagnostics.
- Signed statements about who published an archive.
- External vocabulary packages shared by many rule sets.

## Stable contract (`1.0.0`)

A `1.0.0` release requires:

- multiple independent package authors and checking-engine consumers;
- a second implementation that passes the conformance suite;
- stable capability and diagnostic semantics;
- reproducible package validation; and
- an explicit deprecation and security-response policy.

## Open design questions

- How should canonical concepts reference bSDD, IDS, and non-IFC vocabularies
  without making one service mandatory?
- Which duplicate-property cases are conflicts versus precedence policies?
- How should type-level versus occurrence-level property sources be represented?
- Which template-composition features lower cleanly to declarative normalized
  data without becoming a hidden programming language?
- How should localized diagnostics and remediation guidance be standardized?

## Non-goals

- Shipping package-provided executable checking logic.
- Owning IFC parsing, geometry kernels, or application runtime IRs.
- Treating folders or property sets as universal semantic hierarchies.
- Giving Axioval-owned repositories special registry trust.
- Claiming a documentation example is a normative DIN or IFC compliance rule.
