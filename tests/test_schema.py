# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Pkl modules: that they are the contract's, and what they accept."""

from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import conformance, contract, packages, pkl_schema
from tests.pkl_text import Text

ROOT = Path(__file__).resolve().parents[1]


class SchemaTests(unittest.TestCase):
    def evaluated(self, *texts: str) -> list[object]:
        """What modules evaluate to that lie in this project."""
        with TemporaryDirectory(prefix=".pkl-", dir=ROOT) as folder:
            files = []
            for index, text in enumerate(texts):
                files.append(Path(folder) / f"m{index}.pkl")
                files[-1].write_text(text, encoding="utf-8")
            return packages.evaluate(files, ROOT)

    def refused(self, text: str, reason: str) -> None:
        with self.assertRaisesRegex(packages.PackageError, reason):
            self.evaluated(text)

    def test_the_modules_are_the_contracts(self) -> None:
        for name, text in pkl_schema.modules().items():
            written = (pkl_schema.SCHEMA / name).read_text(encoding="utf-8")
            self.assertEqual(written, text, f"run scripts/pkl_schema.py: {name}")

    def test_every_valid_document_can_be_written_in_pkl(self) -> None:
        writer, documents = Text(), {}
        for case, package in conformance.cases():
            if case["valid"]:
                ruleset = [package["ruleset"]] if package["ruleset"] else []
                for document in ruleset + package["definitions"]:
                    checked = contract.check(document)
                    documents[contract.digest(checked.document)] = (
                        case["id"],
                        document,
                    )
        self.assertGreater(len(documents), 200)
        texts = [writer.document(d, contract.kind_of(d)) for _, d in documents.values()]
        for (digest, (case, _)), value in zip(
            documents.items(), self.evaluated(*texts), strict=True
        ):
            self.assertEqual(
                contract.digest(contract.check(value).document), digest, case
            )

    def test_an_entry_takes_its_id_from_its_key(self) -> None:
        [value] = self.evaluated(
            'amends "@mcs/Definitions.pkl"\n'
            'package { id = "org.example:terms"; name { default = "Terms" }; version = "1.0.0" }\n'
            'sources { ["org.example:norm"] { kind = "standard"; designation = "N"\n'
            '  title { default = "Norm" } } }\n'
        )
        self.assertEqual(value["sources"]["org.example:norm"]["id"], "org.example:norm")
        self.assertEqual(value["schemaVersion"], contract.FIRST_VERSION)

    def test_pkl_refuses_what_the_contract_does(self) -> None:
        package = 'amends "@mcs/Definitions.pkl"\npackage {{ id = {}; name {{ default = {} }}; version = {} }}\n'
        good = ('"org.example:terms"', '"Terms"', '"1.0.0"')
        self.evaluated(package.format(*good))
        self.refused(package.format('"terms"', *good[1:]), "Type constraint")
        self.refused(package.format(good[0], '" "', good[2]), "Type constraint")
        self.refused(package.format(*good[:2], '"1.0"'), "Type constraint")
        self.refused(package.format(*good) + 'unknown = "x"\n', "unknown")
        self.refused(
            package.format(*good)
            + 'sources { ["org.example:a"] { id = "org.example:b"; kind = "standard"\n'
            '  designation = "N"; title { default = "Norm" } } }\n',
            "Type constraint",
        )

    def test_a_module_reads_nothing_but_modules(self) -> None:
        self.refused(
            'x = read("file:///etc/hostname").text\n', "Refusing to read resource"
        )
        self.refused('x = read("env:HOME")\n', "Refusing to read resource")
        self.refused(
            'import "/etc/hostname" as h\nx = h\n', "Refusing to load module|not found"
        )


class IfcNamesTests(unittest.TestCase):
    def test_a_name_belongs_to_one_release(self) -> None:
        text = (
            'import "@ifc/versions/Ifc4.pkl" as ifc4\nimport "@ifc/versions/Ifc4x3.pkl" as ifc4x3\n'
            'import "@mcs/adapters/Ifc.pkl" as ifc\n'
            'wall = ifc.entityExternalName(ifc4.entity("IfcWall"))\n'
            'fire = ifc.name(ifc4x3.release, "FireRating")\n'
        )
        with TemporaryDirectory(prefix=".pkl-", dir=ROOT) as folder:
            file = Path(folder) / "names.pkl"
            file.write_text(text, encoding="utf-8")
            [value] = packages.evaluate([file], ROOT)
        ifc = "https://identifier.buildingsmart.org/uri/buildingsmart/ifc"
        self.assertEqual(value["wall"], {"typeSystem": f"{ifc}/4", "name": "IfcWall"})
        self.assertEqual(
            value["fire"], {"typeSystem": f"{ifc}/4.3", "name": "FireRating"}
        )


if __name__ == "__main__":
    unittest.main()
