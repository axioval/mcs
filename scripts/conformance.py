# SPDX-License-Identifier: AGPL-3.0-or-later
"""The conformance cases of the package format, in `conformance/`.

A case is a package of `bases.json` with a change to it (a JSON Patch, RFC
6902), and whether an engine must accept the result. A valid case states the
format version it needs and the digest of each document; a refused one what
refuses it: the `structure` the schema states, the `names` the registries
know, the `meaning` of what it says, or the `archive` carrying it.

This module decides what the contract alone can: structure, names, versions
and digests. An engine decides the rest.

    python3 scripts/conformance.py          check the cases
    python3 scripts/conformance.py --write  state the versions and digests anew
"""

from __future__ import annotations

import copy
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

if __package__:
    from . import contract
else:
    import contract

CASES = Path(__file__).resolve().parents[1] / "conformance"
#: What the contract finds by itself, by the error it raises.
FOUND = {contract.ContractError: "structure", contract.UnknownName: "names"}


def read(name: str) -> Any:
    return json.loads(
        (CASES / name).read_text(encoding="utf-8"), parse_constant=_no_json
    )


def _no_json(constant: str) -> None:
    raise ValueError(f"JSON has no {constant}")


def files() -> list[str]:
    """The files of cases; `bases.json` holds what they change, and
    `archives.json` lists archives, which are files of their own."""
    others = ("bases.json", "archives.json")
    return sorted(path.name for path in CASES.glob("*.json") if path.name not in others)


def patched(document: Any, change: list[dict[str, Any]]) -> Any:
    """A document with a JSON Patch applied: additions, replacements, removals."""
    document = copy.deepcopy(document)
    for step in change:
        *parents, name = (
            part.replace("~1", "/").replace("~0", "~")
            for part in step["path"].split("/")[1:]
        )
        place = document
        for parent in parents:
            place = place[int(parent) if type(place) is list else parent]
        value = copy.deepcopy(step.get("value"))
        if type(place) is dict:
            if step["op"] == "remove":
                del place[name]
            else:
                place[name] = value
        elif step["op"] == "add":
            place.insert(len(place) if name == "-" else int(name), value)
        elif step["op"] == "remove":
            del place[int(name)]
        else:
            place[int(name)] = value
    return document


def package(case: dict[str, Any], bases: dict[str, Any]) -> dict[str, Any]:
    """The documents of a case: its rule set, if any, and definition packages."""
    base = bases[case["base"]]
    documents = {"ruleset": base.get("ruleset"), "definitions": base["definitions"]}
    return patched(documents, case["change"])


def checked(documents: dict[str, Any]) -> list[contract.Checked]:
    """Every document checked, the rule set first."""
    ruleset = documents["ruleset"]
    results = [] if ruleset is None else [contract.check(ruleset, contract.RULESET)]
    return results + [
        contract.check(document, contract.DEFINITIONS)
        for document in documents["definitions"]
    ]


def stated(results: list[contract.Checked]) -> dict[str, Any]:
    """What a valid case states of its documents."""
    return {
        "needs": max((result.needs for result in results), key=contract.version),
        "digests": [contract.digest(result.document) for result in results],
    }


def cases() -> Iterator[tuple[dict[str, Any], dict[str, Any]]]:
    """Every case with its documents."""
    bases = read("bases.json")["bases"]
    for name in files():
        for case in read(name)["cases"]:
            yield case, package(case, bases)


def problems() -> list[str]:
    """What the contract decides differently from what the cases state."""
    found, ids = [], set()
    for case, documents in cases():
        if case["id"] in ids:
            found.append(f"{case['id']} is stated twice")
        ids.add(case["id"])
        try:
            results = checked(documents)
        except contract.ContractError as error:
            level = FOUND[type(error)]
            if case.get("refusedBy") != level:
                found.append(
                    f"{case['id']} ({case['title']}): refused by its {level}: {error}"
                )
            continue
        if case.get("refusedBy") in FOUND.values():
            found.append(
                f"{case['id']} ({case['title']}): not refused by its {case['refusedBy']}"
            )
        elif case["valid"]:
            expected = {key: case.get(key) for key in ("needs", "digests")}
            if expected != stated(results):
                found.append(f"{case['id']} ({case['title']}): {stated(results)}")
    return found


def render(value: Any, indent: int = 0) -> str:
    """JSON with short values on one line."""
    pad, plain = "  " * indent, json.dumps(value, ensure_ascii=False, allow_nan=False)
    if type(value) in (dict, list) and value and (len(plain) > 100 or indent < 3):
        if type(value) is dict:
            entries = [
                f"{json.dumps(key, ensure_ascii=False)}: {render(item, indent + 1)}"
                for key, item in value.items()
            ]
        else:
            entries = [render(item, indent + 1) for item in value]
        opening, closing = "{}" if type(value) is dict else "[]"
        inner = ",\n".join(f"{pad}  {entry}" for entry in entries)
        return f"{opening}\n{inner}\n{pad}{closing}"
    return plain


def write() -> None:
    """State the version and digests of every valid case anew."""
    bases = read("bases.json")["bases"]
    for name in files():
        content = read(name)
        for case in content["cases"]:
            for key in ("needs", "digests"):
                case.pop(key, None)
            if case["valid"]:
                case.update(stated(checked(package(case, bases))))
        (CASES / name).write_text(render(content) + "\n", encoding="utf-8")


def main(arguments: list[str]) -> int:
    if "--write" in arguments:
        write()
    found = problems()
    for problem in found:
        print(problem, file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
