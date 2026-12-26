# Axioval MCS

This repository owns the Model Checking Specification: the format in which
rules for building models are written down and shared.

## Where things are

- `contract/` states the format as data: JSON Schemas, and registries of the
  checks, measured values and relationships. Everything else follows it.
- `conformance/` holds the packages and archives a reader must accept or refuse;
  see its README.
- `schema/` is the Pkl package `axioval.mcs`. Its modules are written by
  `scripts/pkl_schema.py`; never edit them. Only `schema/adapters/` is by hand.
- `scripts/` holds the tool `mcs` (`mcs.py`, `packages.py`, `contract.py`), the
  generators and the gate.
- `examples/` holds small packages with tests. Concrete rules appear only here
  and in `conformance/`; official and community rule sets live elsewhere and
  have the same trust.
- `docs/` is the MkDocs source; see its AGENTS.md.

## Rules

- The format is stated once. Nothing here states a second time what the contract
  says, and nothing decides what only an engine can: `mcs pack` and `verify` ask
  the program `axioval`.
- A valid document stays valid. A new part gets `x-since` with the coming
  version, a description, its German text in `contract/mcs.schema.de.json`, and
  conformance cases.
- The engine drives most changes; `CONTRIBUTING.md` tells how both repositories
  change together.
- Packages are data. No reader ever runs code of a package.
- No IFC import, geometry or checking algorithms here.

## Validation

Run `./scripts/check.sh`, with the engine's `axioval` on the `PATH` or named by
`AXIOVAL` to run the examples too. For the documentation run
`npx --yes markdownlint-cli2@0.18.1`, install `requirements-docs.txt` and run
`mkdocs build --strict`.
