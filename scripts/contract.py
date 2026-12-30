# SPDX-License-Identifier: AGPL-3.0-or-later
"""The package contract, read from `contract/`.

`contract/mcs.schema.json` states the structure of the normalized documents,
`contract/checks.json` and `contract/measured.json` the checks and measured
values they may name. This module walks a document along the schema once and
returns three things: whether it conforms, its normal form, and the format
version it needs.

The schema uses a small part of JSON Schema 2020-12. `default` is the value a
normal form leaves out, and five annotations add to it: `x-version`, the
version of the contract; `x-since`, the version that brought a part;
`x-optional-since`, the version from which it may be left out;
`x-keyed-by`, the member of its entries a map is keyed by; and `x-unique-by`,
the member no two entries of a list share. What a schema cannot state, such as
a reference that names nothing, is for a checking engine to refuse; the
conformance cases say what.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

CONTRACT = Path(__file__).resolve().parents[1] / "contract"
#: The version every part without `x-since` came with.
FIRST_VERSION = "0.1.0"
RULESET, DEFINITIONS, TEST = "RuleSetPackage", "DefinitionPackage", "PackageTest"
CHECK_NAMESPACE = "axioval:capability."
MEASURED_SET = "axioval:measured"


class ContractError(ValueError):
    """A document does not conform; the message names the place."""


class UnknownName(ContractError):
    """A document names a check or measured value the registries do not have."""


@dataclass
class Checked:
    """A document that conforms, in its normal form."""

    document: dict[str, Any]
    #: The lowest format version the document needs.
    needs: str
    #: What needs it, for a version above the first.
    because: str | None


@dataclass
class _Walk:
    definitions: dict[str, Any]
    needs: tuple[int, ...] = field(default_factory=lambda: version(FIRST_VERSION))
    because: str | None = None

    def came_with(self, schema: dict[str, Any], what: str) -> None:
        since = schema.get("x-since")
        if since is not None and version(since) > self.needs:
            self.needs, self.because = version(since), what


def version(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split("."))


@cache
def read(name: str) -> dict[str, Any]:
    file = CONTRACT / name
    if file.is_file():
        return json.loads(file.read_text(encoding="utf-8"))
    # Inside `mcs.pyz` the contract lies beside this module.
    return json.loads(__loader__.get_data(f"contract-data/{name}"))


def format_version() -> str:
    """The format version `contract/` states."""
    return read("mcs.schema.json")["x-version"]


def kind_of(document: Any) -> str:
    """Whether a document is a rule set, a definition package or a test."""
    if type(document) is not dict:
        raise ContractError("a document must be an object")
    if "models" in document:
        return TEST
    return (
        RULESET
        if "root" in document or "definitionPackages" in document
        else DEFINITIONS
    )


def check(document: Any, kind: str | None = None) -> Checked:
    """Check a document's structure and return its normal form.

    A document states the version it needs, or a later one; stating less than
    it uses is refused, since a reader of that version could not read it.
    """
    if kind is None:
        kind = kind_of(document)
    if type(document) is not dict:
        raise ContractError("a document must be an object")
    stated = document.get("schemaVersion")
    versioned = type(stated) is str and re.fullmatch(r"\d+\.\d+\.\d+", stated)
    if versioned and version(stated) > version(format_version()):
        raise ContractError(
            f"the document needs MCS {stated}; this contract is {format_version()}"
        )
    walk = _Walk(read("mcs.schema.json")["$defs"])
    normal = _value(document, {"$ref": f"#/$defs/{kind}"}, walk, "")
    _registries(normal, walk, "")
    if version(normal["schemaVersion"]) < walk.needs:
        raise ContractError(
            f"schemaVersion states {stated}, but {walk.because} needs "
            f"{'.'.join(map(str, walk.needs))}"
        )
    return Checked(normal, ".".join(map(str, walk.needs)), walk.because)


def check_against(name: str, value: Any) -> dict[str, Any]:
    """The normal form of a manifest or of an archive's metadata, by its schema."""
    schema = read(name)
    return _value(value, schema, _Walk(schema["$defs"]), "")


def digest(document: dict[str, Any]) -> str:
    """The digest a document is pinned by: of its normal form, as RFC 8785 JSON."""
    return "sha256:" + hashlib.sha256(canonical(document)).hexdigest()


def _fail(path: str, reason: str) -> None:
    raise ContractError(f"{path or 'document'}: {reason}")


def _shown(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 80 else text[:77] + "..."


def _resolve(
    schema: dict[str, Any], walk: _Walk, what: str
) -> tuple[dict[str, Any], str]:
    """Follow references, noting the version of each part passed."""
    name = ""
    while "$ref" in schema:
        walk.came_with(schema, what)
        name = schema["$ref"].rsplit("/", 1)[1]
        schema = walk.definitions[name]
    walk.came_with(schema, what)
    return schema, name


def _tag(branch: dict[str, Any], walk: _Walk) -> tuple[str, str] | None:
    """The property a branch of a tagged union is told by, and its value."""
    for name, schema in branch.get("properties", {}).items():
        if "const" in schema:
            return name, schema["const"]
    return None


def _value(value: Any, schema: dict[str, Any], walk: _Walk, path: str) -> Any:
    schema, name = _resolve(schema, walk, path)
    union = [
        b for b in schema.get("oneOf", schema.get("anyOf", ())) if b != {"type": "null"}
    ]
    if union:
        return _union(value, union, walk, path, name)
    if value is None:
        _fail(path, "must not be null")
    expected = schema.get("type")
    types = {expected} if type(expected) is str else set(expected or ())
    if type(value) is dict and "object" in types:
        return _object(value, schema, walk, path)
    if type(value) is list and "array" in types:
        return _array(value, schema, walk, path)
    if type(value) is bool and "boolean" in types:
        return value
    if type(value) in (int, float) and types & {"number", "integer"}:
        if "number" not in types and type(value) is not int:
            _fail(path, f"{_shown(value)} is not a whole number")
        return _number(value, schema, path)
    if type(value) is str and "string" in types:
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            _fail(path, f"{_shown(value)} is not valid: {schema['description']}")
        return value
    article = (
        "an" if (first := min(types) if types else "") in ("object", "array") else "a"
    )
    _fail(path, f"must be {article} {first}, not {_shown(value)}")


def _number(value: float, schema: dict[str, Any], path: str) -> float:
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        _fail(path, "must be a finite number")
    if "minimum" in schema and value < schema["minimum"]:
        _fail(path, f"must be at least {schema['minimum']}")
    if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
        _fail(path, f"must be greater than {schema['exclusiveMinimum']}")
    return value


def _union(
    value: Any, branches: list[dict[str, Any]], walk: _Walk, path: str, name: str
) -> Any:
    if len(branches) == 1 and "const" not in branches[0]:
        return _value(value, branches[0], walk, path)
    if all("const" in branch for branch in branches):
        for branch in branches:
            if value == branch["const"] and type(value) is type(branch["const"]):
                walk.came_with(branch, f"{path} `{value}`")
                return value
        _fail(
            path,
            f"{_shown(value)} is none of {', '.join(b['const'] for b in branches)}",
        )
    tags = [_tag(branch, walk) for branch in branches]
    if all(tag is not None and tag[0] == tags[0][0] for tag in tags):
        key = tags[0][0]
        if type(value) is not dict or type(value.get(key)) is not str:
            _fail(path, f"must be an object with a `{key}`")
        for branch, tag in zip(branches, tags, strict=True):
            if tag[1] == value[key]:
                walk.came_with(branch, f"{path} `{value[key]}`")
                return _object(value, branch, walk, path)
        _fail(path, f"unknown {key} `{value[key]}`")
    for branch in branches:
        if _fits(value, branch, walk):
            return _value(value, branch, walk, path)
    _fail(path, f"{_shown(value)} has none of the forms allowed here")


def _fits(value: Any, schema: dict[str, Any], walk: _Walk) -> bool:
    """Whether a value has the outer shape of a schema, to pick a branch by."""
    while "$ref" in schema:
        schema = walk.definitions[schema["$ref"].rsplit("/", 1)[1]]
    branches = schema.get("oneOf", schema.get("anyOf"))
    if branches:
        return any(_fits(value, branch, walk) for branch in branches)
    if "const" in schema:
        return value == schema["const"]
    if schema.get("type") == "object":
        tag = _tag(schema, walk)
        return (
            type(value) is dict
            and set(schema.get("required", ())) <= value.keys()
            and (tag is None or value.get(tag[0]) == tag[1])
        )
    return {"string": str, "array": list, "boolean": bool}.get(
        schema.get("type")
    ) is type(value)


def nullable(schema: dict[str, Any]) -> bool:
    """Whether a member may be null, which says the same as leaving it out."""
    return "null" in schema.get("type", ()) or {"type": "null"} in schema.get(
        "anyOf", ()
    )


def _object(
    value: dict[str, Any], schema: dict[str, Any], walk: _Walk, path: str
) -> dict:
    properties = schema.get("properties", {})
    required = schema.get("required", ())
    rest = schema.get("additionalProperties")
    result = {}
    for name, item in value.items():
        inner = f"{path}.{name}" if path else name
        if name in properties:
            part = properties[name]
            if "const" in part:
                if item != part["const"]:
                    _fail(inner, f"must be {_shown(part['const'])}, not {_shown(item)}")
                result[name] = item
                continue
            if item is None and name not in required and nullable(part):
                continue
            before = walk.needs, walk.because
            normal = _value(item, part, walk, inner)
            # What equals its default says nothing, so the normal form leaves it out.
            if (
                name not in required
                and "default" in part
                and _same(normal, part["default"])
            ):
                walk.needs, walk.because = before
                continue
            result[name] = normal
        elif type(rest) is dict:
            inner = f"{path}[{name}]"
            if "propertyNames" in schema:
                _value(name, schema["propertyNames"], walk, inner)
            result[name] = _value(item, rest, walk, inner)
            keyed_by = schema.get("x-keyed-by")
            if keyed_by is not None and result[name].get(keyed_by) != name:
                _fail(
                    inner, f"its `{keyed_by}` is {_shown(result[name].get(keyed_by))}"
                )
        else:
            _fail(path, f"unknown member `{name}`")
    # What only a later version lets one leave out needs that version.
    for name, part in properties.items():
        if "x-optional-since" in part and name not in result:
            walk.came_with(
                {"x-since": part["x-optional-since"]}, f"{path} without `{name}`"
            )
    missing = [name for name in required if name not in value]
    if missing:
        _fail(path, f"lacks {', '.join(f'`{name}`' for name in missing)}")
    if len(result) < schema.get("minProperties", 0):
        _fail(path, "must not be empty")
    return result


def _array(
    value: list[Any], schema: dict[str, Any], walk: _Walk, path: str
) -> list[Any]:
    if len(value) < schema.get("minItems", 0):
        _fail(path, "must not be empty")
    # An entry with an id is named by it, which says more than its position.
    names = [
        item["id"] if type(item) is dict and type(item.get("id")) is str else index
        for index, item in enumerate(value)
    ]
    result = [
        _value(item, schema["items"], walk, f"{path}[{name}]")
        for name, item in zip(names, value, strict=True)
    ]
    if schema.get("uniqueItems"):
        seen = set()
        for index, item in enumerate(result):
            key = canonical(item)
            if key in seen:
                _fail(f"{path}[{index}]", f"{_shown(item)} is listed twice")
            seen.add(key)
    unique_by = schema.get("x-unique-by")
    if unique_by is not None:
        # An entry that is a text alone, such as a package named by its id, is told by it.
        told = [item if type(item) is str else item.get(unique_by) for item in result]
        for index, name in enumerate(told):
            if name in told[:index]:
                _fail(f"{path}[{name}]", "is used twice in one list")
    return result


def _same(value: Any, default: Any) -> bool:
    return type(value) is type(default) and value == default


def _registries(node: Any, walk: _Walk, path: str) -> None:
    """Note the versions of the checks and measured values a document names.

    A name in the format's own namespace must be one the registries know; other
    namespaces belong to the hosts that provide them.
    """
    if type(node) is list:
        for index, item in enumerate(node):
            _registries(item, walk, f"{path}[{index}]")
        return
    if type(node) is not dict:
        return
    capability = node.get("capability")
    if type(capability) is str and capability.startswith(CHECK_NAMESPACE):
        entry = _entries("checks.json", "checks").get(capability)
        if entry is None:
            raise UnknownName(f"{path}.capability: unknown check `{capability}`")
        walk.came_with(entry, f"{path}.capability `{capability}`")
        for name in node.get("parameters", {}):
            for parameter in entry["parameters"]:
                if parameter["name"] == name:
                    walk.came_with(parameter, f"{path}.parameters `{name}`")
    if node.get("propertySet") == MEASURED_SET and type(node.get("property")) is str:
        _measured(node["property"], "values", walk, f"{path}.property")
    reserved = read("mcs.schema.json")["x-reserved-sets"].get(node.get("propertySet"))
    if reserved is not None:
        walk.came_with({"x-since": reserved}, f"{path}.propertySet")
    for member, since in read("mcs.schema.json")["x-parameter-references"].items():
        # `@name` in place of a name stands for a parameter of the rule, here
        # in a node of any kind or, as `zone.value`, of one.
        kind, _, member = member.rpartition(".")
        if kind and node.get("kind") != kind:
            continue
        stated = node.get(member)
        for name in stated if type(stated) is list else [stated]:
            if type(name) is str and name.startswith("@"):
                walk.came_with({"x-since": since}, f"{path}.{member} `{name}`")
    if node.get("kind") == "measured" and type(node.get("name")) is str:
        _measured(node["name"], "members", walk, f"{path}.name")
    for name, item in node.items():
        _registries(item, walk, f"{path}.{name}" if path else name)


def _measured(call: str, section: str, walk: _Walk, path: str) -> None:
    """Note the version of a measured name; an engine checks its parameters."""
    name, *parameters = call.split(";")
    entry = _entries("measured.json", section).get(name.strip().lower())
    if entry is None:
        raise UnknownName(f"{path}: unknown measured name `{name}`")
    walk.came_with(entry, f"{path} `{name}`")
    for parameter in parameters:
        key, _, stated = parameter.partition("=")
        key = key.strip().lower()
        for known in entry["parameters"]:
            if known["name"] == key:
                walk.came_with(known, f"{path} `{key}`")
                if stated.strip().startswith("@") and "x-references-since" in known:
                    since = {"x-since": known["x-references-since"]}
                    walk.came_with(since, f"{path} `{key}`, one of the rule's,")


@cache
def _entries(file: str, section: str) -> dict[str, dict[str, Any]]:
    return {entry.get("id", entry.get("name")): entry for entry in read(file)[section]}


def canonical(value: Any) -> bytes:
    """A JSON value as RFC 8785 writes it: one text for one value."""
    return _canonical(value).encode("utf-8")


def _canonical(value: Any) -> str:
    if value is None or type(value) is bool:
        return json.dumps(value)
    if type(value) is str:
        return json.dumps(value, ensure_ascii=False)
    if type(value) in (int, float):
        return _canonical_number(float(value))
    if type(value) is list:
        return "[" + ",".join(map(_canonical, value)) + "]"
    # RFC 8785 orders names by their UTF-16 code units.
    names = sorted(value, key=lambda name: name.encode("utf-16-be"))
    return (
        "{"
        + ",".join(
            f"{json.dumps(n, ensure_ascii=False)}:{_canonical(value[n])}" for n in names
        )
        + "}"
    )


def _canonical_number(value: float) -> str:
    """A number as ECMAScript writes it."""
    if value == 0:
        return "0"
    sign, text = ("-", repr(-value)) if value < 0 else ("", repr(value))
    mantissa, _, exponent = text.partition("e")
    whole, _, fraction = mantissa.partition(".")
    if fraction == "0":
        fraction = ""
    digits = (whole + fraction).lstrip("0")
    point = len(whole) + int(exponent or 0) - (len(whole + fraction) - len(digits))
    digits = digits.rstrip("0")
    if len(digits) <= point <= 21:
        return sign + digits + "0" * (point - len(digits))
    if 0 < point <= 21:
        return f"{sign}{digits[:point]}.{digits[point:]}"
    if -6 < point <= 0:
        return f"{sign}0.{'0' * -point}{digits}"
    power = point - 1
    tail = f".{digits[1:]}" if len(digits) > 1 else ""
    return f"{sign}{digits[0]}{tail}e{'+' if power > 0 else '-'}{abs(power)}"
