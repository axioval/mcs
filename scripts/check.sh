#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# The gate: the contract, the conformance cases, the Pkl modules, the examples
# and what a release would publish. With the engine's program `axioval` on the
# PATH, or named by AXIOVAL, the examples also run on their models;
# MCS_REQUIRE_ENGINE=1 fails without it.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
export PATH="$HOME/.local/bin:$PATH"

python3 scripts/pkl_schema.py --check
python3 scripts/conformance.py
python3 -m unittest discover -s tests

# The pinned packages are still what the lock files say.
for project in . schema; do
  before="$(sha256sum "$project/PklProject.deps.json")"
  pkl project resolve "$project" >/dev/null
  if [[ "$before" != "$(sha256sum "$project/PklProject.deps.json")" ]]; then
    echo "$project/PklProject.deps.json was out of date; commit it as it is now" >&2
    exit 1
  fi
done

release="$(mktemp -d)"
trap 'rm -rf "$release"' EXIT
scripts/release.sh "$release"
# The tool works by itself, away from this repository.
examples="$PWD/examples"
(cd "$release" && ./mcs.pyz --version && ./mcs.pyz check "$examples/minimal" >/dev/null)
