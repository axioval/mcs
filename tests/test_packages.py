# SPDX-License-Identifier: AGPL-3.0-or-later
"""Package folders and archives, as far as they need no engine."""

from __future__ import annotations

import json
import shutil
import unittest
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from scripts import archive_cases, contract, mcs, packages

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


@contextmanager
def copied(name: str) -> Iterator[Path]:
    """An example copied to a folder of this project, to change it."""
    with TemporaryDirectory(prefix=".example-", dir=ROOT) as folder:
        yield Path(shutil.copytree(EXAMPLES / name, Path(folder) / name))


@contextmanager
def written_in_json() -> Iterator[Path]:
    """A package folder of plain JSON, in no project."""
    with TemporaryDirectory() as temporary:
        folder = Path(temporary).resolve()
        rules = archive_cases.with_image(archive_cases.ruleset())
        for name, document in (
            ("rules.json", rules),
            ("terms.json", archive_cases.definitions()),
        ):
            (folder / name).write_text(json.dumps(document), encoding="utf-8")
        (folder / "images").mkdir()
        (folder / "images/wall.svg").write_bytes(archive_cases.SVG)
        (folder / "tests/models").mkdir(parents=True)
        (folder / "tests/walls.json").write_text(
            json.dumps(archive_cases.test()), "utf-8"
        )
        shutil.copy(archive_cases.MODEL, folder / "tests/models/walls.ifc")
        (folder / "README.md").write_text("# Rules\n", encoding="utf-8")
        manifest = {
            "manifestVersion": "0.2.0",
            "ruleset": "rules.json",
            "definitions": ["terms.json"],
        }
        (folder / "axioval.json").write_text(json.dumps(manifest), encoding="utf-8")
        yield folder


class FolderTests(unittest.TestCase):
    def refused(self, folder: Path, reason: str) -> None:
        with self.assertRaisesRegex(packages.PackageError, reason):
            packages.load(folder)

    def test_every_example_is_a_package(self) -> None:
        for manifest in sorted(EXAMPLES.glob("*/axioval.json")):
            package = packages.load(manifest.parent)
            if package.ruleset is not None:
                self.assertTrue(package.tests, f"{manifest.parent.name} has no test")
                [test] = package.tests
                rules = {r["id"] for r in package.ruleset.value["root"]["rules"]}
                self.assertEqual(set(test.value["expect"]) - rules, set())

    def test_the_example_pins_the_library_beside_it(self) -> None:
        [library] = packages.load(EXAMPLES / "template-library").definitions
        rules = packages.load(EXAMPLES / "installed-library").ruleset.value
        [pinned] = [used for used in rules["definitionPackages"] if type(used) is dict]
        self.assertEqual(
            pinned, archive_cases.pin(library.value), "scripts/mcs.py check prints it"
        )

    def test_a_folder_of_json_needs_no_pkl(self) -> None:
        with written_in_json() as folder, mock.patch.dict("os.environ", {"PATH": ""}):
            package = packages.load(folder)
            contents = packages.members(package)
        self.assertEqual(
            list(contents),
            [
                "mimetype",
                "META-INF/mcs.json",
                "about/README.md",
                "files/images/wall.svg",
                packages.definition_member("org.example:terms"),
                "normalized/ruleset.json",
                "tests/models/walls.ifc",
                "tests/walls.json",
            ],
        )
        self.assertNotIn("source", json.loads(contents["META-INF/mcs.json"]))

    def test_a_folder_states_what_it_holds(self) -> None:
        with written_in_json() as folder:
            manifest = folder / "axioval.json"
            for change, reason in (
                ({"ruleset": "../rules.json"}, "is not valid"),
                ({"ruleset": "no.json"}, "holds no no.json"),
                ({"kind": "ruleset"}, "unknown member `kind`"),
                ({"manifestVersion": "0.1.0"}, 'must be "0.2.0"'),
                ({"ruleset": None, "definitions": []}, "names no document"),
            ):
                original = manifest.read_text("utf-8")
                manifest.write_text(json.dumps(json.loads(original) | change), "utf-8")
                self.refused(folder, reason)
                manifest.write_text(original, "utf-8")
            packages.load(folder)
            (folder / "images/wall.svg").unlink()
            self.refused(folder, "holds no images/wall.svg")
            (folder / "tests/models/walls.ifc").unlink()
            (folder / "images/wall.svg").write_bytes(archive_cases.SVG)
            self.refused(folder, "holds no models/walls.ifc")
            manifest.unlink()
            self.refused(folder, "holds no axioval.json")

    def test_a_file_that_leaves_the_folder_is_refused(self) -> None:
        with written_in_json() as folder, TemporaryDirectory() as other:
            outside = Path(other) / "wall.svg"
            outside.write_bytes(archive_cases.SVG)
            (folder / "images/wall.svg").unlink()
            (folder / "images/wall.svg").symlink_to(outside)
            self.refused(folder, "holds no images/wall.svg")

    def test_a_document_says_nothing_twice(self) -> None:
        with written_in_json() as folder:
            rules = folder / "rules.json"
            text = rules.read_text("utf-8")
            rules.write_text(
                text.replace('{"schemaVersion"', '{"root": 1, "schemaVersion"', 1)
            )
            self.refused(folder, "a member is stated twice")
            rules.write_text(text[:-1])
            self.refused(folder, "rules.json")


class ArchiveTests(unittest.TestCase):
    def test_the_same_package_gives_the_same_bytes(self) -> None:
        with TemporaryDirectory() as temporary:
            for name in ("one", "two"):
                output = Path(temporary) / f"{name}.mcs"
                metadata = packages.pack(EXAMPLES / "minimal", output, unchecked=True)
            one, two = (
                Path(temporary, f"{name}.mcs").read_bytes() for name in ("one", "two")
            )
            self.assertEqual(one, two)
        self.assertEqual(
            metadata["package"],
            {
                "kind": "ruleset",
                "id": "axioval:example.ruleset",
                "version": "0.2.0",
                "schemaVersion": "0.2.0",
            },
        )

    def test_a_documents_hash_is_the_digest_it_is_pinned_by(self) -> None:
        package = packages.load(EXAMPLES / "template-library")
        inventory = json.loads(packages.members(package)[packages.METADATA])[
            "inventory"
        ]
        [entry] = [entry for entry in inventory if entry["role"] == "definition"]
        self.assertEqual("sha256:" + entry["sha256"], package.definitions[0].digest)

    def test_the_sources_evaluate_again_by_themselves(self) -> None:
        with TemporaryDirectory() as temporary:
            archive = Path(temporary) / "rules.mcs"
            metadata = packages.pack(EXAMPLES / "minimal", archive, unchecked=True)
            folder = Path(temporary).resolve() / "sources"
            folder.mkdir()
            packages._verify_sources(archive, metadata, metadata["source"], folder)
            # A document that is not what its source says is found.
            metadata["inventory"] = [
                entry | {"sha256": "0" * 64} if entry["role"] == "ruleset" else entry
                for entry in metadata["inventory"]
            ]
            with self.assertRaisesRegex(
                packages.PackageError, "is not what .*ruleset.pkl"
            ):
                packages._verify_sources(archive, metadata, metadata["source"], folder)

    def test_sources_lie_in_the_project(self) -> None:
        with TemporaryDirectory() as outside, copied("template-library") as folder:
            other = Path(outside) / "names.pkl"
            other.write_text('name = "x"\n', encoding="utf-8")
            module = folder / "definitions.pkl"
            module.write_text(
                module.read_text("utf-8") + f'local other = import("{other}")\n'
            )
            with self.assertRaises(packages.PackageError):
                packages.members(packages.load(folder))

    def test_an_archive_is_read_by_its_metadata(self) -> None:
        cases = archive_cases.FOLDER
        self.assertEqual(
            packages.inspect(cases / "tests.mcs")["package"]["id"], "org.example:rules"
        )
        with self.assertRaisesRegex(packages.PackageError, "its layout is 0.1.0"):
            packages.inspect(cases / "layout-0.1.0-ruleset.mcs")
        with self.assertRaisesRegex(packages.PackageError, "no MCS archive"):
            packages.inspect(ROOT / "README.md")
        with self.assertRaisesRegex(contract.ContractError, "unknown member `note`"):
            packages.inspect(cases / "metadata-unknown-member.mcs")

    def test_the_listed_archives_are_the_files(self) -> None:
        listed = json.loads(
            (archive_cases.FOLDER.parent / "archives.json").read_text("utf-8")
        )
        files = {case["file"]: case["sha256"] for case in listed["cases"]}
        found = {
            f"archives/{file.name}": file for file in archive_cases.FOLDER.iterdir()
        }
        self.assertEqual(set(files), set(found))
        for name, digest in files.items():
            self.assertEqual(
                archive_cases.hashlib.sha256(found[name].read_bytes()).hexdigest(),
                digest,
            )
        # A valid archive's metadata is what the contract states.
        for case in listed["cases"]:
            if case["valid"] and "layout-0.1.0" not in case["file"]:
                packages.inspect(archive_cases.FOLDER.parent / case["file"])

    def test_without_an_engine_nothing_is_certified(self) -> None:
        with TemporaryDirectory() as temporary, written_in_json() as folder:
            output = Path(temporary) / "rules.mcs"
            with mock.patch.dict("os.environ", {"PATH": "", "AXIOVAL": ""}):
                with self.assertRaisesRegex(packages.PackageError, "needs `axioval`"):
                    packages.pack(folder, output)
                self.assertFalse(output.exists())
                packages.pack(folder, output, unchecked=True)
                with self.assertRaisesRegex(packages.PackageError, "needs `axioval`"):
                    packages.verify(output)


class CommandTests(unittest.TestCase):
    def run_(self, *arguments: str) -> tuple[int, str, str]:
        with (
            mock.patch("sys.stdout", StringIO()) as out,
            mock.patch("sys.stderr", StringIO()) as err,
        ):
            return mcs.main(list(arguments)), out.getvalue(), err.getvalue()

    def test_check_prints_the_digest_a_package_is_pinned_by(self) -> None:
        with written_in_json() as folder:
            status, out, _ = self.run_("check", str(folder / "terms.json"))
            self.assertEqual(status, 0)
            [found] = json.loads(out)
            pinned = archive_cases.pin(archive_cases.definitions())
            self.assertEqual({key: found[key] for key in pinned}, pinned)
            self.assertEqual(found["needs"], "0.1.0")
            status, out, _ = self.run_("check", str(folder))
            self.assertEqual(
                [entry["kind"] for entry in json.loads(out)],
                ["RuleSetPackage", "DefinitionPackage", "PackageTest"],
            )

    def test_check_names_the_place_that_does_not_conform(self) -> None:
        with written_in_json() as folder:
            file = folder / "terms.json"
            document = json.loads(file.read_text("utf-8"))
            document["package"]["version"] = "one"
            file.write_text(json.dumps(document), "utf-8")
            status, out, err = self.run_("check", str(file))
            self.assertEqual((status, out), (1, ""))
            self.assertRegex(err, r'terms.json: package.version: "one" is not valid')

    def test_pack_and_inspect(self) -> None:
        with written_in_json() as folder, TemporaryDirectory() as temporary:
            output = str(Path(temporary) / "out/rules.mcs")
            status, packed, _ = self.run_("pack", str(folder), output, "--unchecked")
            self.assertEqual(status, 0)
            self.assertEqual(self.run_("inspect", output), (0, packed, ""))
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(archive.read("mimetype"), packages.MIMETYPE)


if __name__ == "__main__":
    unittest.main()
