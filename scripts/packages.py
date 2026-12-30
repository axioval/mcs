# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rule packages: the folder an author writes, and the `.mcs` archive of it.

A folder holds an `axioval.json` naming its documents, which are Pkl modules or
plain JSON; the files those documents name; and its tests, every document in
`tests/` with their files in folders below. `docs/mcs-format.md` states the
archive.

This module evaluates the Pkl, checks every document against the contract and
writes the archive. What the contract cannot decide, whether a package means
something and passes its tests, an engine does: `axioval` on the `PATH`, or
the program `AXIOVAL` names.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import unquote, urlparse

if __package__:
    from . import contract
else:
    import contract

MIMETYPE = b"application/vnd.axioval.mcs+zip"
FORMAT, FORMAT_VERSION = "axioval.mcs", "0.2.0"
METADATA = "META-INF/mcs.json"
MANIFEST = "axioval.json"
RULESET_MEMBER = "normalized/ruleset.json"
ABOUT = ("README*", "LICENSE*", "NOTICE*")
#: ZIP knows no earlier time, and an archive's bytes must not depend on when
#: it was written.
TIMESTAMP = (1980, 1, 1, 0, 0, 0)


class PackageError(ValueError):
    """A package cannot be read, written or verified; the message says why."""


def _fail(message: str) -> None:
    raise PackageError(message)


# Pkl ------------------------------------------------------------------------


def _program(name: str, variable: str, why: str) -> str:
    program = shutil.which(os.environ.get(variable) or name)
    if program is None:
        _fail(f"{why} needs `{name}` on the PATH, or {variable} naming it")
    return program


def _run(command: list[str], folder: Path) -> str:
    result = subprocess.run(
        command, cwd=folder, text=True, capture_output=True, check=False
    )
    if result.returncode:
        _fail(
            "\n".join(
                text.strip() for text in (result.stdout, result.stderr) if text.strip()
            )
        )
    return result.stdout


def _pkl(*arguments: str, root: Path) -> str:
    return _run([_program("pkl", "PKL", "evaluating Pkl"), *arguments], root)


def pkl_version() -> str:
    [version] = re.findall(r"^Pkl (\S+)", _pkl("--version", root=Path.cwd()))[:1] or [
        ""
    ]
    return version or _fail("`pkl --version` states no version")


def evaluate(modules: Sequence[Path], root: Path) -> list[Any]:
    """What Pkl modules evaluate to.

    A module may import modules below `root`, the standard library and the
    packages `PklProject.deps.json` pins by checksum, and read nothing else.
    """
    if not modules:
        return []
    with tempfile.TemporaryDirectory(prefix="mcs-") as temporary:
        _pkl(
            "eval",
            "--format=json",
            f"--root-dir={root}",
            "--allowed-modules=file:,pkl:,package:,projectpackage:",
            f"--allowed-resources=prop:pkl.outputFormat,{_package_addresses(root)}",
            "--timeout=60",
            # Pkl orders the modules itself, so each gets a file of its own.
            f"--output-path={temporary}/%{{moduleDir}}/%{{moduleName}}.json",
            *(str(module.relative_to(root)) for module in modules),
            root=root,
        )
        written = [Path(temporary, module.relative_to(root)) for module in modules]
        return [
            _json(file.with_suffix(".json").read_text("utf-8"), str(module))
            for file, module in zip(written, modules, strict=True)
        ]


def _package_addresses(root: Path) -> str:
    """The addresses Pkl may fetch the pinned packages from."""
    lock = root / "PklProject.deps.json"
    entries = (
        _json(lock.read_text("utf-8"), str(lock))["resolvedDependencies"]
        if lock.is_file()
        else {}
    )
    hosts = {
        urlparse(entry["uri"].removeprefix("project")).netloc
        for entry in entries.values()
        if entry["type"] == "remote"
    }
    # The packages themselves lie wherever their metadata says; Pkl holds them
    # to the checksum pinned here.
    return ",".join(
        [f"https://{re.escape(host)}/.*" for host in sorted(hosts)]
        + [r"https://github\.com/.*", r"https://[a-z-]*\.githubusercontent\.com/.*"]
    )


def _imported(modules: Sequence[Path], root: Path) -> set[Path]:
    """Every file below `root` the modules are evaluated from."""
    if not modules:
        return set()
    graph = _json(
        _pkl(
            "analyze",
            "imports",
            "--format=json",
            f"--root-dir={root}",
            *map(str, modules),
            root=root,
        ),
        "pkl analyze imports",
    )
    files = {
        Path(unquote(urlparse(uri).path)).resolve()
        for uri in graph["resolvedImports"].values()
        if uri.startswith("file:")
    }
    for file in files:
        if not file.is_relative_to(root):
            _fail(f"{file} lies outside {root}")
    return files


def _json(text: str, where: str) -> Any:
    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result = dict(pairs)
        if len(result) != len(pairs):
            _fail(f"{where}: a member is stated twice")
        return result

    try:
        return json.loads(text, object_pairs_hook=unique)
    except json.JSONDecodeError as error:
        _fail(f"{where}: {error}")


# The folder -----------------------------------------------------------------


@dataclass
class Document:
    """A document of a package in its normal form."""

    #: The file it was read from.
    file: Path
    member: str
    value: dict[str, Any]

    @property
    def content(self) -> bytes:
        return contract.canonical(self.value)

    @property
    def digest(self) -> str:
        return contract.digest(self.value)


@dataclass
class Package:
    """A rule package, read from its folder."""

    folder: Path
    #: The nearest folder at or above it with a `PklProject`, or itself.
    root: Path
    ruleset: Document | None
    definitions: list[Document]
    tests: list[Document]
    #: Files by their path in the archive.
    files: dict[str, tuple[str, bytes]] = field(default_factory=dict)

    @property
    def documents(self) -> list[Document]:
        return [
            *([self.ruleset] if self.ruleset else []),
            *self.definitions,
            *self.tests,
        ]

    @property
    def identity(self) -> dict[str, str]:
        named = self.ruleset or self.definitions[0]
        newest = max(
            (d.value["schemaVersion"] for d in self.documents), key=contract.version
        )
        return {
            "kind": "ruleset" if self.ruleset else "definitions",
            "id": named.value["package"]["id"],
            "version": named.value["package"]["version"],
            "schemaVersion": newest,
        }


def definition_member(package_id: str) -> str:
    """Where an archive keeps a definition package: named by its id."""
    name = hashlib.sha256(package_id.encode()).hexdigest()[:16]
    return f"normalized/definitions/{name}.json"


def load(folder: Path) -> Package:
    """Read, evaluate and check the package in a folder."""
    folder = folder.resolve()
    manifest_file = folder / MANIFEST
    if not manifest_file.is_file():
        _fail(f"{folder} holds no {MANIFEST}")
    try:
        manifest = contract.check_against(
            "manifest.schema.json",
            _json(manifest_file.read_text("utf-8"), str(manifest_file)),
        )
    except contract.ContractError as error:
        _fail(f"{manifest_file}: {error}")
    root = next(
        (p for p in (folder, *folder.parents) if (p / "PklProject").is_file()), folder
    )
    ruleset = [_inside(folder, manifest["ruleset"])] if "ruleset" in manifest else []
    definitions = [_inside(folder, path) for path in manifest.get("definitions", ())]
    if not ruleset and not definitions:
        _fail(f"{manifest_file} names no document")
    tests = sorted(
        file
        for file in (folder / "tests").glob("*")
        if file.suffix in (".pkl", ".json")
    )
    values = read(ruleset + definitions + tests, root)
    package = Package(
        folder,
        root,
        Document(
            ruleset[0], RULESET_MEMBER, _checked(ruleset[0], values, contract.RULESET)
        )
        if ruleset
        else None,
        [_definitions(file, values) for file in definitions],
        [_test(file, values) for file in tests],
    )
    package.files = dict(_files(package))
    return package


def read(files: Sequence[Path], root: Path) -> dict[Path, Any]:
    """The value of every document: evaluated Pkl, or JSON as it is."""
    modules = [file for file in files if file.suffix == ".pkl"]
    values = dict(zip(modules, evaluate(modules, root), strict=True))
    for file in files:
        if file.suffix == ".json":
            values[file] = _json(file.read_text("utf-8"), str(file))
    return values


def _checked(file: Path, values: dict[Path, Any], kind: str) -> dict[str, Any]:
    try:
        return contract.check(values[file], kind).document
    except contract.ContractError as error:
        _fail(f"{file}: {error}")


def _definitions(file: Path, values: dict[Path, Any]) -> Document:
    value = _checked(file, values, contract.DEFINITIONS)
    return Document(file, definition_member(value["package"]["id"]), value)


def _test(file: Path, values: dict[Path, Any]) -> Document:
    value = _checked(file, values, contract.TEST)
    return Document(file, f"tests/{value['id']}.json", value)


def _inside(folder: Path, path: str) -> Path:
    """A file a package names, which must lie in its folder."""
    file = folder / PurePosixPath(path)
    if not file.is_file() or not file.resolve().is_relative_to(folder):
        _fail(f"{folder} holds no {path}")
    return file


def _files(package: Package) -> Iterator[tuple[str, tuple[str, bytes]]]:
    """The files that come along: what the documents name, and what tells of
    the package."""
    for document in (package.ruleset, *package.definitions):
        for path in _named(document.value if document else None):
            yield f"files/{path}", ("file", _inside(package.folder, path).read_bytes())
    for test in package.tests:
        for kind in ("models", "terrain", "zones", "pointClouds"):
            for named in test.value.get(kind, []):
                file = _inside(package.folder / "tests", named["path"])
                yield f"tests/{named['path']}", ("testFile", file.read_bytes())
    for pattern in ABOUT:
        # A repository's licence holds for the packages in it.
        folders = (
            (package.folder, package.root)
            if pattern == "LICENSE*"
            else (package.folder,)
        )
        found = next((f for f in (sorted(p.glob(pattern)) for p in folders) if f), [])
        for file in found:
            yield f"about/{file.name}", ("about", file.read_bytes())


def _named(value: Any) -> Iterator[str]:
    """The files a document names: explanatory images and table files."""
    if type(value) is dict:
        if type(value.get("path")) is str and (
            "mediaType" in value or value.get("type") == "tableFile"
        ):
            yield value["path"]
        for item in value.values():
            yield from _named(item)
    elif type(value) is list:
        for item in value:
            yield from _named(item)


# The archive ----------------------------------------------------------------


def _sources(package: Package) -> tuple[dict[str, bytes], dict[str, Any]] | None:
    """The sources of a package that is written in Pkl, and what the metadata
    states of them. JSON documents are their own source."""
    modules = [d.file for d in package.documents if d.file.suffix == ".pkl"]
    if not modules:
        return None
    files = {package.folder / MANIFEST, *(d.file for d in package.documents)}
    project = package.root / "PklProject"
    if project.is_file():
        modules.append(project)
        lock = package.root / "PklProject.deps.json"
        files |= {lock} if lock.is_file() else set()
    files |= _imported(modules, package.root)
    inside = package.folder.relative_to(package.root)
    stated = {
        "language": "pkl",
        "languageVersion": pkl_version(),
        "packageRoot": PurePosixPath("source", inside).as_posix(),
        "modules": {
            d.file.relative_to(package.folder).as_posix(): d.member
            for d in package.documents
        },
    }
    return {
        PurePosixPath(
            "source", file.relative_to(package.root)
        ).as_posix(): file.read_bytes()
        for file in files
    }, stated


def members(package: Package) -> dict[str, bytes]:
    """Every member of a package's archive, in order."""
    held = {d.member: (_role(d.member), d.content) for d in package.documents}
    if len(held) != len(package.documents):
        _fail("two documents of the package have one id")
    held |= package.files
    metadata: dict[str, Any] = {
        "format": FORMAT,
        "formatVersion": FORMAT_VERSION,
        "mediaType": MIMETYPE.decode(),
        "package": package.identity,
    }
    if sources := _sources(package):
        files, metadata["source"] = sources
        held |= {path: ("source", content) for path, content in files.items()}
    metadata["inventory"] = [
        {
            "path": path,
            "role": role,
            "size": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        }
        for path, (role, content) in sorted(held.items())
    ]
    contract.check_against("archive.schema.json", metadata)
    return {
        "mimetype": MIMETYPE,
        METADATA: contract.canonical(metadata),
        **{path: held[path][1] for path in sorted(held)},
    }


def _role(member: str) -> str:
    if member == RULESET_MEMBER:
        return "ruleset"
    return "definition" if member.startswith("normalized/") else "test"


def write(contents: dict[str, bytes], output: Path) -> None:
    """Write an archive: the same members give the same bytes."""
    with zipfile.ZipFile(output, "w", allowZip64=False) as archive:
        for index, (path, content) in enumerate(contents.items()):
            info = zipfile.ZipInfo(path, TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED if index else zipfile.ZIP_STORED
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, content, compresslevel=9)


def inspect(archive: Path) -> dict[str, Any]:
    """An archive's metadata, as it states it."""
    try:
        with zipfile.ZipFile(archive) as opened:
            text = opened.read(METADATA).decode("utf-8")
    except (OSError, KeyError, UnicodeDecodeError, zipfile.BadZipFile) as error:
        _fail(f"{archive}: no MCS archive: {error}")
    metadata = _json(text, METADATA)
    stated = metadata.get("formatVersion") if type(metadata) is dict else None
    if stated != FORMAT_VERSION:
        _fail(
            f"{archive}: its layout is {stated}; `axioval validate` reads every layout"
        )
    return contract.check_against("archive.schema.json", metadata)


# An engine ------------------------------------------------------------------


def engine(archive: Path, definitions: Sequence[Path], tests: bool) -> None:
    """Have an engine read the archive, compile its rules and run its tests."""
    program = _program("axioval", "AXIOVAL", "checking what a package means")
    given = [part for path in definitions for part in ("--definitions", str(path))]
    ruleset = inspect(archive)["package"]["kind"] == "ruleset"
    option = "--ruleset" if ruleset else "--definitions"
    _run([program, "validate", option, str(archive), *given], Path.cwd())
    if tests and ruleset:
        _run([program, "test", str(archive), *given], Path.cwd())


def pack(
    folder: Path,
    output: Path,
    definitions: Sequence[Path] = (),
    unchecked: bool = False,
) -> dict[str, Any]:
    """Write the archive of the package in `folder`, once an engine accepts it."""
    package = load(folder)
    contents = members(package)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mcs-", dir=output.parent) as temporary:
        draft = Path(temporary) / output.name
        write(contents, draft)
        if not unchecked:
            engine(draft, definitions, bool(package.tests))
        draft.replace(output)
    return inspect(output)


def verify(archive: Path, definitions: Sequence[Path] = ()) -> dict[str, Any]:
    """Certify an archive: an engine accepts it and its tests pass, and its
    sources, if it carries any, still evaluate to the documents in it."""
    metadata = inspect(archive)
    roles = {entry["role"] for entry in metadata["inventory"]}
    engine(archive, definitions, "test" in roles)
    if source := metadata.get("source"):
        with tempfile.TemporaryDirectory(prefix="mcs-") as temporary:
            _verify_sources(archive, metadata, source, Path(temporary).resolve())
    return metadata


def _verify_sources(
    archive: Path, metadata: dict[str, Any], source: dict[str, Any], folder: Path
) -> None:
    # The engine has checked every name and size by now.
    with zipfile.ZipFile(archive) as opened:
        for entry in metadata["inventory"]:
            if entry["role"] == "source":
                opened.extract(entry["path"], folder)
    package = folder / source["packageRoot"]
    root = folder / "source"
    files = {package / module: member for module, member in source["modules"].items()}
    digests = {
        entry["path"]: "sha256:" + entry["sha256"] for entry in metadata["inventory"]
    }
    for file, value in read(list(files), root).items():
        found = contract.digest(contract.check(value, kind_of(files[file])).document)
        if found != digests[files[file]]:
            _fail(
                f"{archive}: {files[file]} is not what {file.relative_to(root)} evaluates to"
            )


def kind_of(member: str) -> str:
    """The kind of document a member holds."""
    return {
        "ruleset": contract.RULESET,
        "definition": contract.DEFINITIONS,
        "test": contract.TEST,
    }[_role(member)]
