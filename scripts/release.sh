#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Builds what a release publishes into a folder:
#
#   axioval.mcs@<version>      the Pkl package's metadata, served by the website
#   axioval.mcs@<version>.zip  the Pkl package
#   mcs.pyz                    the tool, in one file
#
# Usage: scripts/release.sh OUTPUT [--write]
#
# The metadata names the checksum of the package. It is committed under docs/,
# from where the website serves it; this fails if what is committed is not what
# is built, and writes it with --write.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
output="$(mkdir -p "$1" && cd "$1" && pwd)"
export PATH="$HOME/.local/bin:$PATH"

pkl project package --skip-publish-check --output-path "$output" "$root/schema" >/dev/null
metadata="$(find "$output" -name 'axioval.mcs@*' ! -name '*.zip' ! -name '*.sha256')"
published="$root/docs/$(basename "$metadata")"
if [[ "${2:-}" == "--write" ]]; then
  cp "$metadata" "$published"
elif ! cmp -s "$metadata" "$published"; then
  echo "$published is not the metadata of the package built here." >&2
  echo "A released version never changes: raise the version in schema/PklProject" >&2
  echo "and contract/, or run scripts/release.sh $1 --write before the release." >&2
  exit 1
fi

python3 - "$root" "$output/mcs.pyz" <<'PYTHON'
import sys
import zipfile
from pathlib import Path

root, output = map(Path, sys.argv[1:])
files = {
    "__main__.py": root / "scripts/mcs.py",
    "contract.py": root / "scripts/contract.py",
    "packages.py": root / "scripts/packages.py",
    "LICENSE": root / "scripts/LICENSE",
}
files |= {f"contract-data/{file.name}": file for file in (root / "contract").glob("*.json")}
with output.open("wb") as opened:
    opened.write(b"#!/usr/bin/env python3\n")
    with zipfile.ZipFile(opened, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, file in sorted(files.items()):
            archive.writestr(zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0)), file.read_bytes())
output.chmod(0o755)
PYTHON
