# Contributing to Axioval MCS

Thank you for improving the vendor-neutral authoring and interchange contract.
Contract changes affect package authors, registries, and checking applications,
so contributions need executable evidence, not only prose.

## Before opening a change

1. Search existing issues and the [roadmap](https://github.com/axioval/mcs/blob/main/ROADMAP.md).
2. Explain which layer changes: vocabulary, template, instance, manifest,
   normalization, or application capability.
3. State compatibility and security implications.
4. For domain claims, link an authoritative public source where possible and
   distinguish normative requirements from examples.

## Repository boundaries

- `contract/` states the format. Everything else follows it.
- `conformance/` holds what a reader must accept and refuse.
- `schema/` is written from the contract by `scripts/pkl_schema.py`; only
  `schema/adapters/` is written by hand.
- `examples/` and `conformance/` are the **only** places for concrete rules.
- Production rulesets live in separate repositories.
- IFC parsing, geometry, and checking algorithms do not belong here.
- Axioval-owned packages receive no registry or trust privilege.

## Development setup

Requirements:

- Pkl `0.32.1` (pinned in `.pkl-version`);
- Python 3.11 or newer; and
- [`uv`](https://docs.astral.sh/uv/) for ephemeral tooling.

Run the schema gate:

??? example "Show source or commands"
    ```bash
    PATH="$HOME/.local/bin:$PATH" ./scripts/check.sh
    ```

Build and lint the documentation exactly as CI does:

??? example "Show source or commands"
    ```bash
    npx --yes markdownlint-cli2@0.18.1
    python -m pip install --disable-pip-version-check -r requirements-docs.txt
    mkdocs build --strict
    ```

Lint and format Python changes:

??? example "Show source or commands"
    ```bash
    uvx ruff format scripts tests
    uvx ruff check scripts tests
    ```

## Changing the format

Most changes start in the engine, which can do something new. In a checkout of
`axioval/engine` beside this one, `scripts/mcs_contract.py propose ../mcs` writes
what it has and the contract lacks into `contract/`. Then, here:

1. Review the proposal. Give every new part an `x-since` with the coming format
   version and a description; `contract/mcs.schema.de.json` holds the German one.
2. Raise `x-version`, the `$id`s and the version in `schema/PklProject` if the
   last version is released, and copy its contract to `docs/contract/<version>/`
   so that it stays published.
3. Run `scripts/pkl_schema.py`.
4. Add conformance cases: one that uses the part, and one for each way to get it
   wrong. `scripts/conformance.py --write` fills in versions and digests.
5. Commit, pin the commit in the engine with `scripts/mcs_contract.py pin ../mcs`,
   and raise the engine revision in `.github/workflows/validate.yml`.

A document that is valid stays valid: a new version only adds. What a reader
of an older version would misread must need the new version.

## Releasing

Commit `docs/axioval.mcs@<version>`, which `scripts/release.sh` writes, then push
the tag `v<version>`. The release workflow builds the Pkl package and `mcs.pyz`,
checks them against what is committed, and publishes them.

## Property and object modeling

Prefer stable canonical concepts plus explicit external bindings.

- Do not make a property set own a property.
- Use an optional property-set qualifier only when exact placement is normative.
- Keep presentation folders cosmetic.
- Put expected facts in a rule assertion, not in applicability when doing so
  would hide violating objects.

## Documentation style

The Pages site is built from `docs/` with MkDocs Material. Use:

- short task-oriented pages;
- plain language on the homepage and first-time reader journey;
- local accessible SVG diagrams with readable mobile variants;
- collapsed source panels in step-by-step tutorials;
- no en or em dashes in repository Markdown;
- callouts for trust boundaries and normative caveats;
- complete checked examples rather than pseudo-APIs;
- links to authoritative specifications for domain claims; and
- diagrams only when they clarify data flow or ownership.

Root `CONTRIBUTING.md`, `CHANGELOG.md`, `ROADMAP.md`, and `LICENSE` are included
into the site so GitHub and Pages share one source of truth.

## Pull requests

Keep changes reviewable and atomic. Describe:

- the behavior before and after;
- the failure mode being prevented;
- commands run and their real results; and
- migration or rollback considerations.

By contributing, you agree that your contribution is licensed under
[Apache-2.0](https://github.com/axioval/mcs/blob/main/LICENSE), or, for
`scripts/` and `tests/`, under
[AGPL-3.0-or-later](https://github.com/axioval/mcs/blob/main/scripts/LICENSE).
