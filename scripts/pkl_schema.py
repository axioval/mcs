# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the Pkl modules of `schema/` from the contract.

The contract states every type of the format once; the modules authors amend
are those types in Pkl. A type of the contract becomes a class, a set of names
or a checked text of the module `MODULES` puts it in. A type with several forms
told apart by `kind` or `type`, such as `Selector`, becomes an abstract class
with one class for each form: `EntityTypeSelector` for `entityType`.

    python3 scripts/pkl_schema.py          write the modules
    python3 scripts/pkl_schema.py --check  fail if they are not up to date
"""

from __future__ import annotations

import json
import re
import sys
import textwrap
from pathlib import Path
from typing import Any

if __package__:
    from . import contract
else:
    import contract

SCHEMA = Path(__file__).resolve().parents[1] / "schema"

#: The types each module declares, in its order.
MODULES: dict[str, tuple[str, ...]] = {
    "Types": (
        "FormatVersion",
        "Identifier",
        "QualifiedId",
        "ConceptReference",
        "SemanticVersion",
        "DerivedId",
        "CatalogueId",
        "NonBlankText",
        "HttpsAddress",
        "PackagePath",
        "PackageDigest",
        "Sha256",
        "Severity",
        "LocalizedText",
        "Label",
        "PackageMetadata",
    ),
    "Citations": (
        "SourceKind",
        "LocatorKind",
        "PublicationDate",
        "Source",
        "Locator",
        "Citation",
        "ParameterCitation",
    ),
    "Values": (
        "Date",
        "DateTime",
        "ColumnKind",
        "ParameterValue",
        "TableFileColumn",
        "ScalarValue",
    ),
    "Selectors": (
        "RelationshipStep",
        "ComparisonOperator",
        "Quantifier",
        "RelatedQuantifier",
        "TemporalPrecision",
        "SourceField",
        "Discipline",
        "RuleOutcomeKind",
        "Selector",
    ),
    "SelectorValues": (),
    "Expressions": (
        "PropertyScope",
        "ExpressionComparison",
        "AggregateFunction",
        "KeySide",
        "SlopeForm",
        "DecimalSeparator",
        "Expression",
        "Branch",
        "AggregateSource",
    ),
    "Definitions": (
        "ParameterKind",
        "PropertyValueKind",
        "ExternalName",
        "ObjectTypeDefinition",
        "PropertyDefinition",
        "PropertySetDefinition",
        "MeasurementDefinition",
        "TableColumnDefinition",
        "ParameterDefinition",
        "RuleDefinition",
        "ObjectKind",
        "RoleDefinition",
        "RoleMapping",
        "PropertyMapping",
        "ObjectRoles",
        "MappingDefinition",
        "DefinitionPackage",
    ),
    "RuleSets": (
        "UsedDefinitions",
        "PinnedDefinitions",
        "TargetGroup",
        "GroupApplicability",
        "RuleApplicability",
        "Requirement",
        "ImageMediaType",
        "ExplanatoryImage",
        "SeverityBand",
        "SeverityOverride",
        "CategoryLevel",
        "GateCondition",
        "RuleGate",
        "RuleInstance",
        "RuleFolder",
        "ClassificationMode",
        "ClassificationRow",
        "ClassDefinition",
        "ClassificationDefinition",
        "GroupingKey",
        "GroupingDefinition",
        "RelationProperty",
        "RelationKey",
        "RelationDefinition",
        "ValueDefinition",
        "CalculationResults",
        "CatalogueRanges",
        "CatalogueDefinition",
        "RuleSetPackage",
    ),
    "Tests": (
        "TestModel",
        "TestTerrainKind",
        "TestTerrain",
        "TestZones",
        "TestPointCloud",
        "TestExpectation",
        "PackageTest",
    ),
}
#: The documents: their members are the module's own, which a package amends.
DOCUMENTS = {"DefinitionPackage", "RuleSetPackage", "PackageTest"}
#: What a type is called in Pkl, where that differs.
NAMES = {
    "GroupApplicability": "Applicability",
    "QualifiedId": "QualifiedIdentifier",
    "RuleOutcomeKind": "RuleOutcome",
    "TableColumnDefinition": "TableColumn",
}
#: What the class of one form of a type is called after its `kind` or `type`.
FORMS = {
    "AggregateSource": "Source",
    "Expression": "Expression",
    "GroupingKey": "GroupingKey",
    "ParameterValue": "Value",
    "RelationKey": "RelationKey",
    "Selector": "Selector",
}
#: Forms declared beside what they hold: modules that import each other in a
#: circle would be hard to read.
ELSEWHERE = {
    ("ParameterValue", "expression"): "Expressions",
    ("ParameterValue", "selector"): "SelectorValues",
    ("Selector", "expression"): "Expressions",
}
INTRODUCTIONS = {
    "Types": "Identifiers, texts and package metadata.",
    "Citations": "The sources a package cites. They never change a result.",
    "Values": "The values of parameters.",
    "Selectors": "Which objects are meant.",
    "SelectorValues": "A selector as the value of a parameter.",
    "Expressions": "Values a rule computes, as data: no loops, no functions, no code.",
    "Definitions": "A definition package: amend this module to write one.",
    "RuleSets": "A rule set: amend this module to write one.",
    "Tests": "A test of a rule set package: amend this module to write one.",
}
WIDTH = 80


class Writer:
    def __init__(self, schema: dict[str, Any]) -> None:
        self.types = schema["$defs"]
        self.home = {
            name: module for module, names in MODULES.items() for name in names
        }
        missing = self.types.keys() - self.home.keys()
        unknown = self.home.keys() - self.types.keys()
        if missing or unknown:
            raise SystemExit(
                f"MODULES lacks {sorted(missing)} and knows no {sorted(unknown)}"
            )

    # Names ------------------------------------------------------------------

    def named(self, reference: str, module: str) -> str:
        name = reference.rsplit("/", 1)[1]
        home, own = self.home[name], NAMES.get(name, name)
        if home == module:
            return own
        self.imports.add(home)
        return f"{home}.{own}"

    def form(self, name: str, tag: str, module: str) -> str:
        home = ELSEWHERE.get((name, tag), self.home[name])
        own = tag[0].upper() + tag[1:] + FORMS[name]
        if home == module:
            return own
        self.imports.add(home)
        return f"{home}.{own}"

    # Types ------------------------------------------------------------------

    def type(self, part: dict[str, Any], module: str) -> str:
        """The Pkl type of a member or entry."""
        branches = part.get("anyOf") or part.get("oneOf")
        if branches:
            some = [self.type(b, module) for b in branches if b != {"type": "null"}]
            text = "|".join(some)
            if len(some) == len(branches):
                return text
            return f"({text})?" if len(some) > 1 else f"{text}?"
        if "$ref" in part:
            return self.named(part["$ref"], module)
        kind = part["type"]
        if type(kind) is list:
            [kind] = [k for k in kind if k != "null"]
            return self.type({**part, "type": kind}, module) + "?"
        return getattr(self, f"_{kind}")(part, module)

    def _string(self, part: dict[str, Any], module: str) -> str:
        pattern = part.get("pattern")
        if pattern is None:
            return "String"
        if pattern == r"\S":
            return "String(!isBlank)"
        whole = re.fullmatch(r"\^(.*)\$", pattern, re.DOTALL)
        return f'String(matches(Regex(#"{whole.group(1)}"#)))'

    def _boolean(self, part: dict[str, Any], module: str) -> str:
        return "Boolean"

    def _integer(self, part: dict[str, Any], module: str) -> str:
        return "Int"

    def _number(self, part: dict[str, Any], module: str) -> str:
        limits = [
            f"this {sign} {part[name]}"
            for name, sign in (("minimum", ">="), ("exclusiveMinimum", ">"))
            if name in part
        ]
        return f"Number({' && '.join(limits)})" if limits else "Number"

    def _array(self, part: dict[str, Any], module: str) -> str:
        limits = []
        if part.get("minItems"):
            limits.append("!isEmpty")
        if part.get("uniqueItems"):
            limits.append("isDistinct")
        if by := part.get("x-unique-by"):
            limits.append(f"isDistinctBy((it) -> {self.unique(part['items'], by)})")
        return f"Listing<{self.type(part['items'], module)}>" + (
            f"({', '.join(limits)})" if limits else ""
        )

    def unique(self, items: dict[str, Any], member: str) -> str:
        """What tells an entry apart; an entry may be the id alone."""
        named = self.types[items["$ref"].rsplit("/", 1)[1]]
        if "anyOf" in named or "oneOf" in named:
            return f"if (it is String) it else it.{member}"
        return f"it.{member}"

    def _object(self, part: dict[str, Any], module: str) -> str:
        keys = part.get("propertyNames")
        key = self.type(keys, module) if keys else "String"
        entries = self.type(part["additionalProperties"], module)
        limits = ["!isEmpty"] if part.get("minProperties") else []
        if by := part.get("x-keyed-by"):
            limits.append(f"toMap().every((key, value) -> key == value.{by})")
        return f"Mapping<{key}, {entries}>" + (
            f"({', '.join(limits)})" if limits else ""
        )

    def default(self, part: dict[str, Any], module: str) -> str | None:
        """The value a member takes that is left out."""
        by = part.get("x-keyed-by")
        if by:
            # The key says it already.
            return f"new {{\n  default {{ key ->\n    {by} = key\n  }}\n}}"
        if "default" not in part:
            return None
        value = part["default"]
        if value in ([], {}) and type(value) is not bool:
            return "new {}"
        if type(value) is dict:
            # Only a selector has one: every object.
            return f"new {self.form('Selector', value['kind'], module)} {{}}"
        return json.dumps(value)

    # Declarations -----------------------------------------------------------

    def module(self, name: str) -> str:
        self.imports: set[str] = set()
        body: list[str] = []
        for part in MODULES[name]:
            body.append(self.declare(part, name))
        for (union, tag), home in ELSEWHERE.items():
            if home == name:
                [branch] = [b for b in self.branches(union) if tag_of(b) == tag]
                body.append(self.form_class(union, branch, name))
        head = [
            documented(INTRODUCTIONS[name]),
            "///",
            "/// Written by `scripts/pkl_schema.py` from `contract/mcs.schema.json`.",
            f"module axioval.mcs.{name}",
            "",
        ]
        if self.imports:
            head += [f'import "{other}.pkl"' for other in sorted(self.imports)] + [""]
        return "\n".join(head) + "\n" + "\n\n".join(body) + "\n"

    def branches(self, name: str) -> list[dict[str, Any]]:
        part = self.types[name]
        return part.get("oneOf") or part.get("anyOf") or []

    def declare(self, name: str, module: str) -> str:
        part, own = self.types[name], NAMES.get(name, name)
        branches = self.branches(name)
        since = part.get("x-since")
        if branches and all("const" in branch for branch in branches):
            text = part["description"] + "".join(
                f"\n- `{b['const']}`: {b['description']}{came_with(b)}"
                for b in branches
                if "description" in b
            )
            names = " | ".join(json.dumps(branch["const"]) for branch in branches)
            return f"{documented(text, since)}\ntypealias {own} = {names}"
        if name in FORMS:
            return self.union(name, module)
        if name == "ScalarValue":
            forms = [self.form("ParameterValue", tag_of(b), module) for b in branches]
            return f"{documented(part['description'], since)}\ntypealias {own} = {' | '.join(forms)}"
        if branches or "properties" not in part:
            stated = {k: v for k, v in part.items() if k != "description"}
            return (
                f"{documented(part['description'], since)}\n"
                f"typealias {own} = {self.type(stated, module)}"
            )
        members = self.members(part, module)
        if name in DOCUMENTS:
            return f"{documented_plain(part['description'])}\n\n" + "\n\n".join(members)
        return self.class_(own, part, members, since)

    def class_(
        self, name: str, part: dict, members: list[str], since: str | None
    ) -> str:
        text = documented(part["description"], since)
        if not members:
            return f"{text}\nclass {name}"
        return f"{text}\nclass {name} {{\n{indented(chr(10).join(spaced(members)))}\n}}"

    def union(self, name: str, module: str) -> str:
        """An abstract class and a class for each form."""
        part, branches = self.types[name], self.branches(name)
        member = tag_name(branches[0])
        shared = self.shared(name)
        inherited = [
            self.member(key, value, False, module) for key, value in shared.items()
        ]
        base = "\n".join(
            [
                documented(part["description"]),
                f"abstract class {name} {{",
                indented("\n".join(spaced([f"{member}: String", *inherited]))),
                "}",
            ]
        )
        forms = [
            self.form_class(name, branch, module)
            for branch in branches
            if (name, tag_of(branch)) not in ELSEWHERE
        ]
        return "\n\n".join([base, *forms])

    def shared(self, name: str) -> dict[str, Any]:
        """The members every form of a type has alike, such as `label`."""
        first, *others = self.branches(name)
        return {
            key: value
            for key, value in first["properties"].items()
            if "const" not in value
            and key not in first["required"]
            and all(other["properties"].get(key) == value for other in others)
        }

    def form_class(self, union: str, branch: dict[str, Any], module: str) -> str:
        tag, member = tag_of(branch), tag_name(branch)
        own = self.form(union, tag, module)
        base = self.named(f"#/$defs/{union}", module)
        shared = self.shared(union)
        rest = {
            **branch,
            "properties": {
                k: v
                for k, v in branch["properties"].items()
                if k != member and k not in shared
            },
        }
        members = [f'{member}: "{tag}" = "{tag}"', *self.members(rest, module)]
        text = documented(branch["description"], branch.get("x-since"))
        return (
            f"{text}\nclass {own} extends {base} {{\n"
            f"{indented(chr(10).join(spaced(members)))}\n}}"
        )

    def members(self, part: dict[str, Any], module: str) -> list[str]:
        """What must be stated first, then what may be."""
        required = part.get("required", ())
        order = sorted(part["properties"], key=lambda name: name not in required)
        return [
            self.member(name, part["properties"][name], name in required, module)
            for name in order
        ]

    def member(
        self, name: str, part: dict[str, Any], required: bool, module: str
    ) -> str:
        text = f"{quoted(name)}: {self.type(part, module)}"
        default = self.default(part, module)
        if name == "schemaVersion":
            default = json.dumps(
                contract.FIRST_VERSION if module != "Tests" else "0.2.0"
            )
        if default is not None and (
            required is False or name == "schemaVersion" or "\n" in default
        ):
            text += f" = {default}"
        if "description" in part:
            text = f"{documented(part['description'], part.get('x-since'))}\n{text}"
        return text


KEYWORDS = {
    "abstract",
    "amends",
    "as",
    "class",
    "const",
    "else",
    "extends",
    "external",
    "false",
    "fixed",
    "for",
    "function",
    "hidden",
    "if",
    "import",
    "in",
    "is",
    "let",
    "local",
    "module",
    "new",
    "nothing",
    "null",
    "open",
    "out",
    "outer",
    "read",
    "super",
    "this",
    "throw",
    "trace",
    "true",
    "typealias",
    "unknown",
    "when",
    "protected",
    "override",
    "record",
    "delete",
    "case",
    "switch",
    "vararg",
}


def quoted(name: str) -> str:
    return f"`{name}`" if name in KEYWORDS else name


def tag_name(branch: dict[str, Any]) -> str:
    return next(name for name, part in branch["properties"].items() if "const" in part)


def tag_of(branch: dict[str, Any]) -> str:
    return branch["properties"][tag_name(branch)]["const"]


def came_with(part: dict[str, Any]) -> str:
    return f" Since format version {part['x-since']}." if "x-since" in part else ""


def documented(text: str, since: str | None = None) -> str:
    if since is not None:
        text += f"\nSince format version {since}."
    lines = []
    for paragraph in text.split("\n"):
        bullet = paragraph.startswith("- ")
        if lines and not (bullet and lines[-1].startswith(("- ", "  "))):
            lines.append("")
        lines += textwrap.wrap(
            paragraph,
            WIDTH - 4,
            subsequent_indent="  " if bullet else "",
            break_long_words=False,
            break_on_hyphens=False,
        )
    return "\n".join(f"/// {line}".rstrip() for line in lines)


def documented_plain(text: str) -> str:
    return documented(text).replace("///", "//")


def indented(text: str) -> str:
    return textwrap.indent(text, "  ")


def spaced(members: list[str]) -> list[str]:
    """A blank line around every member that says what it is."""
    lines: list[str] = []
    for index, member in enumerate(members):
        if index and (member.startswith("///") or members[index - 1].startswith("///")):
            lines.append("")
        lines.append(member)
    return lines


def modules() -> dict[str, str]:
    """The text of every module, by its file name."""
    writer = Writer(contract.read("mcs.schema.json"))
    return {f"{name}.pkl": writer.module(name) for name in MODULES}


def main(arguments: list[str]) -> int:
    stale = []
    for name, text in modules().items():
        path = SCHEMA / name
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            continue
        stale.append(name)
        if "--check" not in arguments:
            path.write_text(text, encoding="utf-8")
    if "--check" in arguments and stale:
        print(
            f"run scripts/pkl_schema.py: {', '.join(stale)} are out of date",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
