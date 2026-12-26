#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check, pack and verify rule packages of the Model Checking Specification."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__:
    from . import contract, packages
else:
    import packages

    import contract


def _describe(document: dict, name: Path) -> dict[str, str]:
    kind = contract.kind_of(document)
    checked = contract.check(document, kind)
    identity = document["package"] if kind != contract.TEST else document
    stated = {"file": str(name), "kind": kind, "id": identity["id"]}
    if "version" in identity:
        stated["version"] = identity["version"]
    return stated | {
        "needs": checked.needs,
        "digest": contract.digest(checked.document),
    }


def check(paths: list[Path]) -> list[dict[str, str]]:
    """What documents and package folders are, checked against the contract."""
    found = []
    for path in paths:
        if path.is_dir():
            package = packages.load(path)
            found += [
                _describe(document.value, document.file)
                for document in package.documents
            ]
            continue
        file = path.resolve()
        root = next(
            (p for p in file.parents if (p / "PklProject").is_file()), file.parent
        )
        try:
            found.append(_describe(packages.read([file], root)[file], path))
        except contract.ContractError as error:
            raise packages.PackageError(f"{path}: {error}") from error
    return found


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mcs", description=__doc__)
    parser.add_argument(
        "--version", action="version", version=f"mcs {contract.format_version()}"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser(
        "check",
        help="check documents (Pkl or JSON) or package folders against the contract and print "
        "the digest each is pinned by",
    )
    command.add_argument("paths", nargs="+", type=Path, metavar="PATH")
    command = commands.add_parser(
        "pack", help="write the .mcs archive of a package folder"
    )
    command.add_argument("folder", type=Path)
    command.add_argument("output", type=Path, metavar="OUTPUT.mcs")
    command.add_argument(
        "--unchecked",
        action="store_true",
        help="do without an engine: check the structure only, not the meaning or the tests",
    )
    _definitions(command)
    command = commands.add_parser(
        "verify",
        help="have an engine check an archive and run its tests, and evaluate its sources again",
    )
    command.add_argument("archive", type=Path)
    _definitions(command)
    command = commands.add_parser("inspect", help="print an archive's metadata")
    command.add_argument("archive", type=Path)
    options = parser.parse_args(arguments)
    try:
        if options.command == "check":
            result = check(options.paths)
        elif options.command == "pack":
            result = packages.pack(
                options.folder, options.output, options.definitions, options.unchecked
            )
        elif options.command == "verify":
            result = packages.verify(options.archive, options.definitions)
        else:
            result = packages.inspect(options.archive)
    except (packages.PackageError, contract.ContractError) as error:
        print(f"mcs: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


def _definitions(command: argparse.ArgumentParser) -> None:
    command.add_argument(
        "--definitions",
        action="append",
        default=[],
        type=Path,
        metavar="FILE",
        help="a definition package the rule set uses and does not carry: an archive or JSON; "
        "repeat for several",
    )


if __name__ == "__main__":
    raise SystemExit(main())
