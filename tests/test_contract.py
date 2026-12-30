# SPDX-License-Identifier: AGPL-3.0-or-later
"""The contract: what it says of itself, and how documents are read by it."""

from __future__ import annotations

import json
import struct
import unittest
from collections.abc import Iterator
from typing import Any

from scripts import conformance, contract, pkl_schema, reference

#: No check takes a parameter of these kinds, so no valid package has one. A
#: property may be declared to have such a value.
UNUSED = {
    "ParameterKind=objectTypeReference",
    "ParameterKind=reference",
    "ParameterKind=referenceList",
    "ParameterValue:objectTypeReference",
    "ParameterValue:objectTypeReference.includeSubtypes",
    "ParameterValue:objectTypeReference.objectType",
    "ParameterValue:referenceList",
    "ParameterValue:referenceList.value",
}


def schema() -> dict[str, Any]:
    return contract.read("mcs.schema.json")


def nodes(node: Any, path: str = "") -> Iterator[tuple[str, Any]]:
    if type(node) is dict:
        yield path, node
        for key, value in node.items():
            yield from nodes(value, f"{path}/{key}")
    elif type(node) is list:
        for index, value in enumerate(node):
            yield from nodes(value, f"{path}/{index}")


def objects(part: Any, path: str = "") -> Iterator[tuple[str, dict[str, Any]]]:
    """Every object the schema describes, with its members."""
    if "properties" in part:
        yield path, part
        for member, stated in part["properties"].items():
            yield from objects(stated, f"{path}.{member}")
    for key in ("items", "additionalProperties"):
        if type(part.get(key)) is dict:
            yield from objects(part[key], path)
    for form in forms(part):
        yield from objects(
            form, f"{path}:{tag(form)[1]}" if "properties" in form else path
        )


def members() -> Iterator[tuple[str, dict[str, Any], bool]]:
    """Every member a document may have, and whether it must."""
    for name, part in schema()["$defs"].items():
        for path, node in objects(part, name):
            for member, stated in node["properties"].items():
                if "const" not in stated:
                    yield f"{path}.{member}", stated, member in node.get("required", ())


def forms(part: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        b for b in part.get("oneOf", part.get("anyOf", ())) if b != {"type": "null"}
    ]


def tag(branch: dict[str, Any]) -> tuple[str, str]:
    return next(
        (name, part["const"])
        for name, part in branch["properties"].items()
        if "const" in part
    )


def parts() -> set[str]:
    """Everything a document can say: types, forms, members and names."""
    found = set()
    for name, part in schema()["$defs"].items():
        found.add(name)
        found |= {f"{name}.{member}" for member in part.get("properties", ())}
        for form in forms(part):
            if "const" in form:
                found.add(f"{name}={form['const']}")
            elif "properties" in form:
                member, value = tag(form)
                found.add(f"{name}:{value}")
                found |= {
                    f"{name}:{value}.{key}"
                    for key in form["properties"]
                    if key != member
                }
    return found


def said(value: Any, part: dict[str, Any], name: str, found: set[str]) -> None:
    """Note the parts `value` uses."""
    types = schema()["$defs"]
    while "$ref" in part:
        name = part["$ref"].rsplit("/", 1)[1]
        part = types[name]
        found.add(name)
    if value is None:
        return
    choices = forms(part)
    if choices and all("const" in form for form in choices):
        found.add(f"{name}={value}")
    elif len(choices) == 1:
        said(value, choices[0], name, found)
    elif choices:
        for form in choices:
            if "$ref" in form:
                target = types[form["$ref"].rsplit("/", 1)[1]]
                wanted = (
                    "type"
                    if type(value) is str
                    else "oneOf"
                    if "kind" in value
                    else "properties"
                )
                if wanted in target and (
                    type(value) is not str or target["type"] == "string"
                ):
                    return said(value, form, name, found)
            elif type(value) is dict and value.get(tag(form)[0]) == tag(form)[1]:
                found.add(f"{name}:{tag(form)[1]}")
                for member, item in value.items():
                    if member != tag(form)[0]:
                        found.add(f"{name}:{tag(form)[1]}.{member}")
                        said(item, form["properties"][member], "", found)
                return None
    elif type(value) is list:
        for item in value:
            said(item, part["items"], "", found)
    elif type(value) is dict and "properties" in part:
        for member, item in value.items():
            found.add(f"{name}.{member}")
            said(item, part["properties"][member], "", found)
    elif type(value) is dict:
        for item in value.values():
            said(item, part["additionalProperties"], "", found)
    return None


class ContractTests(unittest.TestCase):
    def test_every_version_named_is_one_of_the_format(self) -> None:
        newest = contract.version(contract.format_version())
        for name in (
            "mcs.schema.json",
            "checks.json",
            "measured.json",
            "relationships.json",
        ):
            for path, node in nodes(contract.read(name)):
                if "x-since" in node:
                    since = contract.version(node["x-since"])
                    self.assertLessEqual(since, newest, f"{name}{path}")
                    self.assertGreater(
                        since, contract.version(contract.FIRST_VERSION), path
                    )

    def test_the_schemas_agree_on_the_version(self) -> None:
        version = contract.format_version()
        for name in (
            "mcs.schema.json",
            "manifest.schema.json",
            "archive.schema.json",
            "measurements.schema.json",
        ):
            stated = contract.read(name)
            self.assertEqual(stated["x-version"], version)
            self.assertEqual(
                stated["$id"],
                f"https://axioval.github.io/mcs/contract/{version}/{name}",
            )
        project = (contract.CONTRACT.parent / "schema/PklProject").read_text(
            encoding="utf-8"
        )
        self.assertIn(f'version = "{version}"', project)

    def test_every_part_but_an_operand_says_what_it_is(self) -> None:
        plain = {"operand", "operands", "left", "right", "value"}
        for name, part in schema()["$defs"].items():
            self.assertTrue(part.get("description"), name)
        for path, stated, _ in members():
            if path.rsplit(".", 1)[1] not in plain:
                self.assertTrue(stated.get("description"), path)

    def test_an_optional_member_has_a_default_or_may_be_null(self) -> None:
        for path, stated, required in members():
            if not required:
                self.assertTrue("default" in stated or contract.nullable(stated), path)

    def test_references_name_types_and_every_type_is_used(self) -> None:
        types = schema()["$defs"]
        named = {
            node["$ref"].rsplit("/", 1)[1]
            for _, node in nodes(schema())
            if "$ref" in node
        }
        self.assertEqual(named, set(types))

    def test_the_registries_name_each_entry_once_in_both_languages(self) -> None:
        for name, section, key in (
            ("checks.json", "checks", "id"),
            ("measured.json", "values", "name"),
            ("measured.json", "members", "name"),
            ("relationships.json", "kinds", "id"),
        ):
            entries = contract.read(name)[section]
            keys = [entry[key] for entry in entries]
            self.assertEqual(len(keys), len(set(keys)), section)
            for entry in entries:
                for text in ("label", "help"):
                    self.assertEqual(set(entry[text]), {"en", "de"}, entry[key])


class ReferenceTests(unittest.TestCase):
    def test_every_text_of_the_schemas_is_there_in_german(self) -> None:
        german = contract.read("mcs.schema.de.json")
        self.assertEqual(set(german), set(reference.texts()))
        for english, text in german.items():
            self.assertTrue(text.strip(), english)

    def test_every_part_is_shown_once_in_both_languages(self) -> None:
        pages = sorted((contract.CONTRACT.parent / "docs/reference").glob("*.md"))
        for suffix, language in ((".de.md", "de"), (".md", "en")):
            names = []
            for page in pages:
                if page.name.endswith(".de.md") == (language == "de"):
                    text = page.read_text(encoding="utf-8")
                    names += reference.MARKER.findall(text)
                    self.assertNotIn("<!-- reference", reference.filled(text, language))
            parts = {
                "checks",
                "values",
                "members",
                "relationships",
                "manifest",
                "archive",
            }
            self.assertEqual(
                sorted(names),
                sorted(parts | set(pkl_schema.MODULES) - {"SelectorValues"}),
                suffix,
            )


class NormalFormTests(unittest.TestCase):
    def test_numbers_are_written_as_rfc_8785_does(self) -> None:
        # The vectors of its appendix B.
        for bits, text in {
            0x0000000000000000: "0",
            0x8000000000000000: "0",
            0x0000000000000001: "5e-324",
            0x8000000000000001: "-5e-324",
            0x7FEFFFFFFFFFFFFF: "1.7976931348623157e+308",
            0xFFEFFFFFFFFFFFFF: "-1.7976931348623157e+308",
            0x4340000000000000: "9007199254740992",
            0xC340000000000000: "-9007199254740992",
            0x4430000000000000: "295147905179352830000",
            0x44B52D02C7E14AF5: "9.999999999999997e+22",
            0x44B52D02C7E14AF6: "1e+23",
            0x44B52D02C7E14AF7: "1.0000000000000001e+23",
            0x444B1AE4D6E2EF4E: "999999999999999700000",
            0x444B1AE4D6E2EF4F: "999999999999999900000",
            0x444B1AE4D6E2EF50: "1e+21",
            0x3EB0C6F7A0B5ED8C: "9.999999999999997e-7",
            0x3EB0C6F7A0B5ED8D: "0.000001",
            0x41B3DE4355555553: "333333333.3333332",
            0x41B3DE4355555554: "333333333.33333325",
            0x41B3DE4355555555: "333333333.3333333",
            0x41B3DE4355555556: "333333333.3333334",
            0x41B3DE4355555557: "333333333.33333343",
            0xBECBF647612F3696: "-0.0000033333333333333333",
            0x43143FF3C1CB0959: "1424953923781206.2",
        }.items():
            [number] = struct.unpack(">d", struct.pack(">Q", bits))
            self.assertEqual(contract.canonical(number).decode(), text)

    def test_names_are_ordered_by_their_utf_16_code_units(self) -> None:
        names = {
            "\u20ac": 1,
            "\r": 2,
            "\ufb33": 3,
            "1": 4,
            "\U0001f600": 5,
            "\u0080": 6,
            "ö": 7,
        }
        order = list(json.loads(contract.canonical(names)).values())
        self.assertEqual(order, [2, 4, 6, 7, 1, 5, 3])

    def test_what_says_nothing_is_left_out(self) -> None:
        document = conformance.read("bases.json")["bases"]["walls"]["definitions"][0]
        plain = contract.check(document)
        [template] = document["definitions"].values()
        template |= {"tags": [], "description": None}
        document["definitions"][template["id"]] = template
        document |= {"sources": document.get("sources", {})}
        self.assertEqual(
            contract.digest(contract.check(document).document).split(":")[0], "sha256"
        )
        self.assertNotIn(
            "tags", contract.check(document).document["definitions"][template["id"]]
        )
        self.assertEqual(plain.needs, contract.FIRST_VERSION)

    def test_null_stands_only_where_the_contract_allows_it(self) -> None:
        document = conformance.read("bases.json")["bases"]["walls"]["ruleset"]
        document["root"]["rules"][0]["auxiliary"] = None
        with self.assertRaisesRegex(
            contract.ContractError, "auxiliary: must not be null"
        ):
            contract.check(document)


class ConformanceTests(unittest.TestCase):
    def test_the_contract_decides_the_cases_as_they_state(self) -> None:
        self.assertEqual(conformance.problems(), [])

    def test_the_files_are_written_as_the_scripts_write_them(self) -> None:
        for name in ["bases.json", *conformance.files(), "archives.json"]:
            text = (conformance.CASES / name).read_text(encoding="utf-8")
            self.assertEqual(text, conformance.render(json.loads(text)) + "\n", name)

    def test_a_valid_case_uses_every_part_of_the_format(self) -> None:
        found: set[str] = set()
        for case, documents in conformance.cases():
            if not case["valid"]:
                continue
            if documents["ruleset"] is not None:
                said(
                    documents["ruleset"], {"$ref": "#/$defs/RuleSetPackage"}, "", found
                )
            for document in documents["definitions"]:
                said(document, {"$ref": "#/$defs/DefinitionPackage"}, "", found)
        # The archive cases hold the tests, and a label is alike on every node.
        missing = {
            part
            for part in parts() - found - UNUSED
            if not part.endswith(".label")
            and not part.startswith(
                (
                    "PackageTest",
                    "TestExpectation",
                    "TestModel",
                    "TestPointCloud",
                    "TestTerrain",
                    "TestZones",
                )
            )
        }
        self.assertEqual(missing, set())
        self.assertEqual(UNUSED & found, set(), "used after all: drop them from UNUSED")

    def test_every_level_refuses_something(self) -> None:
        levels = {case.get("refusedBy") for case, _ in conformance.cases()} - {None}
        self.assertEqual(levels, {"structure", "names", "meaning", "archive"})


if __name__ == "__main__":
    unittest.main()
