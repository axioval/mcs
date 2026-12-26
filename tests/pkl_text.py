# SPDX-License-Identifier: AGPL-3.0-or-later
"""Normalized documents written as the Pkl modules an author would write."""

from __future__ import annotations

import json
import re
from typing import Any

from scripts import contract, pkl_schema


class Text(pkl_schema.Writer):
    """Writes a document with the names the generated modules declare."""

    def __init__(self) -> None:
        super().__init__(contract.read("mcs.schema.json"))

    def document(self, value: dict[str, Any], kind: str) -> str:
        module = self.home[kind]
        self.imports: set[str] = set()
        part = self.types[kind]
        members = [
            f"{pkl_schema.quoted(name)} = {self.value(member, part['properties'][name])}"
            for name, member in value.items()
        ]
        imports = "".join(f'import "@mcs/{name}.pkl"\n' for name in pkl_schema.MODULES)
        return f'amends "@mcs/{module}.pkl"\n\n{imports}\n' + "\n".join(members) + "\n"

    def value(self, value: Any, part: dict[str, Any], name: str | None = None) -> str:
        if value is None:
            return "null"
        while "$ref" in part:
            name = part["$ref"].rsplit("/", 1)[1]
            part = self.types[name]
        branches = [
            b for b in part.get("oneOf", part.get("anyOf", ())) if b != {"type": "null"}
        ]
        if branches and not all("const" in b for b in branches):
            if len(branches) == 1:
                return self.value(value, branches[0])
            return self.branch(value, branches, name)
        if type(value) is list:
            return (
                "new Listing {\n"
                + "\n".join(f"({self.value(item, part['items'])})" for item in value)
                + "\n}"
            )
        if type(value) is dict and "properties" in part:
            return self.members(value, part, self.named(f"#/$defs/{name}", ""))
        if type(value) is dict:
            entries = part["additionalProperties"]
            return (
                "new Mapping {\n"
                + "\n".join(
                    f"[{text(key)}] = {self.value(item, entries)}"
                    for key, item in value.items()
                )
                + "\n}"
            )
        return text(value) if type(value) is str else json.dumps(value)

    def branch(
        self, value: Any, branches: list[dict[str, Any]], name: str | None
    ) -> str:
        if type(value) is str:
            return text(value)
        for branch in branches:
            if "$ref" in branch:
                # One selector, or an object that states no `kind`.
                target = self.types[branch["$ref"].rsplit("/", 1)[1]]
                if ("oneOf" if "kind" in value else "properties") in target:
                    return self.value(value, branch)
                continue
            member = pkl_schema.tag_name(branch)
            if value.get(member) == pkl_schema.tag_of(branch):
                union = "ParameterValue" if name == "ScalarValue" else name
                rest = {key: item for key, item in value.items() if key != member}
                return self.members(rest, branch, self.form(union, value[member], ""))
        raise AssertionError(value)

    def members(self, value: dict[str, Any], part: dict[str, Any], own: str) -> str:
        return (
            f"new {own} {{\n"
            + "\n".join(
                f"{pkl_schema.quoted(name)} = {self.value(member, part['properties'][name])}"
                for name, member in value.items()
            )
            + "\n}"
        )


def text(value: str) -> str:
    escaped = (
        json.dumps(value, ensure_ascii=False)
        .replace("\\b", "\\u0008")
        .replace("\\f", "\\u000c")
    )
    return re.sub(r"(?<!\\)((?:\\\\)*)\\u([0-9a-f]{4})", r"\1\\u{\2}", escaped)
