# SPDX-License-Identifier: AGPL-3.0-or-later
"""The examples and archives, judged by the engine's program `axioval`."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts import archive_cases, packages
from tests.test_packages import EXAMPLES, copied

ENGINE = shutil.which(os.environ.get("AXIOVAL") or "axioval")
REQUIRED = os.environ.get("MCS_REQUIRE_ENGINE") == "1"


@unittest.skipUnless(ENGINE or REQUIRED, "no `axioval` at hand")
class EngineTests(unittest.TestCase):
    def test_every_example_passes_its_tests_and_is_verified(self) -> None:
        with TemporaryDirectory() as temporary:
            library = Path(temporary) / "template-library.mcs"
            packages.pack(EXAMPLES / "template-library", library)
            packages.verify(library)
            for manifest in sorted(EXAMPLES.glob("*/axioval.json")):
                name = manifest.parent.name
                if name == "template-library":
                    continue
                given = [library] if name == "installed-library" else []
                with self.subTest(name):
                    archive = Path(temporary) / f"{name}.mcs"
                    packages.pack(manifest.parent, archive, given)
                    metadata = packages.verify(archive, given)
                    self.assertIn(
                        "test", {entry["role"] for entry in metadata["inventory"]}
                    )
            with self.assertRaisesRegex(
                packages.PackageError, "axioval:example.template-library"
            ):
                packages.verify(Path(temporary) / "installed-library.mcs")

    def test_a_package_that_fails_its_test_is_not_written(self) -> None:
        with TemporaryDirectory() as temporary, copied("minimal") as folder:
            test = folder / "tests/walls.pkl"
            text = test.read_text("utf-8")
            test.write_text(text.replace('"1WB82dzjRfq6fJM_BqABSa"', ""), "utf-8")
            output = Path(temporary) / "rules.mcs"
            with self.assertRaisesRegex(packages.PackageError, "FAILED walls"):
                packages.pack(folder, output)
            self.assertFalse(output.exists())

    def test_the_archives_are_read_as_stated(self) -> None:
        library = archive_cases.definitions("org.example:library", "2.1.0")
        cases = json.loads(
            (archive_cases.FOLDER.parent / "archives.json").read_text("utf-8")
        )
        with TemporaryDirectory() as temporary:
            given = Path(temporary) / "library.json"
            given.write_bytes(archive_cases.normal(library))
            for case in cases["cases"]:
                file = str(archive_cases.FOLDER.parent / case["file"])
                # A library is given as definitions; which one it is only
                # matters where it is to be accepted.
                name = case["id"].removeprefix("archives-")
                kind = (
                    "--definitions"
                    if name in ("library", "layout-0.1.0-definitions")
                    else "--ruleset"
                )
                extra = (
                    ["--definitions", str(given)] if name == "pinned-elsewhere" else []
                )
                result = subprocess.run(
                    [ENGINE, "validate", kind, file, *extra],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(
                    result.returncode == 0, case["valid"], (name, result.stderr)
                )


if __name__ == "__main__":
    unittest.main()
