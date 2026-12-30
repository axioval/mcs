# SPDX-License-Identifier: AGPL-3.0-or-later
"""Write the archives an engine must read or refuse, `conformance/archives/`.

`conformance/archives.json` lists them. Most are one small package with one
thing changed, so a refused archive is wrong in exactly one way. The archives of
layout 0.1.0 were written by the tool of that version and are kept as they are.

    python3 scripts/archive_cases.py
"""

from __future__ import annotations

import hashlib
import json
import stat
import struct
import zlib
from collections.abc import Callable
from typing import Any

if __package__:
    from . import conformance, contract, packages
else:
    import packages

    import conformance
    import contract

FOLDER = conformance.CASES / "archives"
MODEL = conformance.CASES.parent / "examples/minimal/tests/models/walls.ifc"
PROPERTY = "axioval:example.ifc.reference"
SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><path d="M0 0h1v1z"/></svg>\n'
Members = dict[str, bytes]


def text(value: str) -> dict[str, str]:
    return {"default": value}


def definitions(
    package_id: str = "org.example:terms", version: str = "1.0.0"
) -> dict[str, Any]:
    """A small definition package: a wall, a property and one template."""
    name = {
        "typeSystem": "https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4.3"
    }
    return {
        "schemaVersion": "0.1.0",
        "package": {"id": package_id, "name": text("Terms"), "version": version},
        "objectTypes": {
            f"{package_id}.wall": {
                "id": f"{package_id}.wall",
                "name": text("Wall"),
                "externalNames": [{**name, "name": "IfcWall"}],
            }
        },
        "properties": {
            f"{package_id}.reference": {
                "id": f"{package_id}.reference",
                "name": text("Reference"),
                "valueKind": "string",
                "externalNames": [{**name, "name": "Reference"}],
            }
        },
        "definitions": {
            f"{package_id}.stated": {
                "id": f"{package_id}.stated",
                "name": text("A property is stated"),
                "capability": "axioval:capability.property-exists",
                "parameters": {
                    "property": {
                        "id": "property",
                        "name": text("Property"),
                        "kind": "propertyReference",
                    }
                },
            }
        },
    }


def ruleset(used: Any = "org.example:terms") -> dict[str, Any]:
    """One rule: every wall states a reference."""
    used_id = used if type(used) is str else used["id"]
    return {
        "schemaVersion": "0.1.0" if type(used) is str else "0.2.0",
        "package": {
            "id": "org.example:rules",
            "name": text("Rules"),
            "version": "1.0.0",
        },
        "definitionPackages": [used],
        "root": {
            "id": "root",
            "name": text("Rules"),
            "rules": [
                {
                    "id": "walls-named",
                    "definitionId": f"{used_id}.stated",
                    "name": text("Walls state a reference"),
                    "parameters": {
                        "property": {
                            "type": "propertyReference",
                            "property": f"{used_id}.reference",
                        }
                    },
                    "applicability": {
                        "kind": "entityType",
                        "objectType": f"{used_id}.wall",
                    },
                }
            ],
        },
    }


def pin(package: dict[str, Any]) -> dict[str, str]:
    return {
        "id": package["package"]["id"],
        "version": package["package"]["version"],
        "digest": contract.digest(contract.check(package).document),
    }


def test() -> dict[str, Any]:
    return {
        "schemaVersion": "0.2.0",
        "id": "walls",
        "name": text("Walls"),
        "models": [{"path": "models/walls.ifc"}],
        "expect": {"walls-named": {"failed": ["27aALoog3H0iktoj3BTqQr"]}},
    }


def on_site() -> dict[str, Any]:
    """The same test with ground, a plot and a scan beside its model."""
    return test() | {
        "schemaVersion": "0.3.0",
        "terrain": [
            {"path": "models/ground.xml", "kind": "original", "accuracyMetres": 0.01}
        ],
        "zones": [{"path": "models/plot.geojson"}],
        "pointClouds": [{"path": "models/scan.las", "accuracyMetres": 0.005}],
    }


def with_image(
    document: dict[str, Any], path: str = "images/wall.svg"
) -> dict[str, Any]:
    document["root"]["rules"][0]["explanatoryImages"] = [
        {
            "id": "wall",
            "path": path,
            "mediaType": "image/svg+xml",
            "alternativeText": text("A wall"),
        }
    ]
    return document


# Archives -------------------------------------------------------------------


def normal(document: dict[str, Any]) -> bytes:
    return contract.canonical(contract.check(document).document)


def package(
    rules: dict[str, Any] | None = None,
    carried: list[dict[str, Any]] | None = None,
    files: Members | None = None,
) -> Members:
    """The members of a package, without its metadata."""
    carried = [definitions()] if carried is None else carried
    held = {packages.definition_member(d["package"]["id"]): normal(d) for d in carried}
    if rules is not None:
        held[packages.RULESET_MEMBER] = normal(rules)
    return held | (files or {})


ROLES = {"files": "file", "about": "about", "source": "source"}


def role(path: str) -> str:
    if path.startswith("normalized/"):
        return "ruleset" if path == packages.RULESET_MEMBER else "definition"
    folder, _, rest = path.partition("/")
    if folder == "tests":
        return "testFile" if "/" in rest else "test"
    return ROLES.get(folder, "file")


def metadata(held: Members, identity: dict[str, str] | None = None) -> dict[str, Any]:
    documents = [
        json.loads(content)
        for path, content in held.items()
        if role(path) in ("ruleset", "definition", "test")
    ]
    main = json.loads(held.get(packages.RULESET_MEMBER) or next(iter(held.values())))
    newest = max((d["schemaVersion"] for d in documents), key=contract.version)
    return {
        "format": packages.FORMAT,
        "formatVersion": packages.FORMAT_VERSION,
        "mediaType": packages.MIMETYPE.decode(),
        "package": identity
        or {
            "kind": "ruleset" if packages.RULESET_MEMBER in held else "definitions",
            "id": main["package"]["id"],
            "version": main["package"]["version"],
            "schemaVersion": newest,
        },
        "inventory": [
            {
                "path": path,
                "role": role(path),
                "size": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
            }
            for path, content in sorted(held.items())
        ],
    }


def members(
    held: Members, change: Callable[[dict[str, Any]], None] | None = None
) -> Members:
    """Every member of the archive, its metadata changed by `change`."""
    stated = metadata(held)
    if change is not None:
        change(stated)
    return {
        "mimetype": packages.MIMETYPE,
        packages.METADATA: contract.canonical(stated),
        **dict(sorted(held.items())),
    }


def archive(entries: list[tuple[str, bytes]], **options: Any) -> bytes:
    """An archive in the one layout the format has, but for `options`."""
    local, central = b"", b""
    for index, (path, content) in enumerate(entries):
        name = path.encode("utf-8")
        flags = 0 if path.isascii() else 0x800
        method = 0 if index == 0 else 8
        date, attributes, extra = 33, (stat.S_IFREG | 0o644) << 16, b""
        if options.get("member") == path:
            method = options.get("method", method)
            date = options.get("date", date)
            attributes = options.get("attributes", attributes)
            extra = options.get("extra", extra)
            flags |= options.get("flags", 0)
        packed = content
        if method == 8:
            deflate = zlib.compressobj(9, zlib.DEFLATED, -15)
            packed = deflate.compress(content) + deflate.flush()
        crc = zlib.crc32(content) ^ (
            options.get("crc", 0) if options.get("member") == path else 0
        )
        shared = struct.pack(
            "<HHHHIIIHH",
            flags,
            method,
            0,
            date,
            crc,
            len(packed),
            len(content),
            len(name),
            len(extra),
        )
        central += (
            struct.pack("<4sHH", b"PK\x01\x02", 3 << 8 | 20, 20)
            + shared
            + struct.pack("<HHHII", 0, 0, 0, attributes, len(local))
            + name
            + extra
        )
        local += struct.pack("<4sH", b"PK\x03\x04", 20) + shared + name + extra + packed
    comment = options.get("comment", b"")
    end = struct.pack(
        "<4sHHHHIIH",
        b"PK\x05\x06",
        0,
        0,
        len(entries),
        len(entries),
        len(central),
        len(local),
        len(comment),
    )
    return local + central + end + comment + options.get("after", b"")


def plain(
    held: Members,
    change: Callable[[dict[str, Any]], None] | None = None,
    **options: Any,
) -> bytes:
    return archive(list(members(held, change).items()), **options)


def cases() -> dict[str, tuple[str, bytes, str | None]]:
    """Every archive by its name: what it shows, its bytes, and what refuses it."""
    terms, library = definitions(), definitions("org.example:library", "2.1.0")
    basic = package(ruleset())
    first = next(path for path in basic if path != packages.RULESET_MEMBER)
    model = {"tests/models/walls.ifc": MODEL.read_bytes()}
    tested = package(ruleset(), files={"tests/walls.json": normal(test()), **model})
    pictured = package(with_image(ruleset()), files={"files/images/wall.svg": SVG})
    found: dict[str, tuple[str, bytes, str | None]] = {}

    def good(name: str, title: str, content: bytes) -> None:
        found[name] = (title, content, None)

    def bad(name: str, title: str, content: bytes, by: str = "archive") -> None:
        found[name] = (title, content, by)

    def stated(
        name: str,
        title: str,
        change: Callable[[dict[str, Any]], None],
        held: Members = basic,
    ) -> None:
        bad(name, title, plain(held, change))

    good("ruleset", "A rule set with the definitions it uses", plain(basic))
    good(
        "library", "A library is a package without rules", plain(package(None, [terms]))
    )
    good("image", "An image a rule names, under `files/`", plain(pictured))
    good("tests", "A test with its model", plain(tested))
    beside = {
        "tests/models/ground.xml": b"<LandXML/>\n",
        "tests/models/plot.geojson": b"{}\n",
        "tests/models/scan.las": b"LASF",
    }
    sited = package(
        ruleset(), files={"tests/walls.json": normal(on_site()), **model, **beside}
    )
    good("test-terrain-and-zones", "A test with ground, zones and a scan", plain(sited))
    good(
        "about",
        "Readme, licence and notices, with any ending",
        plain(
            basic
            | {
                "about/README.md": b"# Rules\n",
                "about/LICENSE": b"-\n",
                "about/NOTICE.txt": b"-\n",
            }
        ),
    )
    good(
        "carried-and-pinned",
        "A definition package carried and pinned too",
        plain(package(ruleset(pin(library)), [library])),
    )
    good(
        "pinned-elsewhere",
        "A pinned definition package need not be carried",
        plain(package(ruleset(pin(library)), [])),
    )
    path = "files/images/wand-außen.svg"
    good(
        "name-beyond-ascii",
        "A member whose name is not ASCII",
        plain(
            package(
                with_image(ruleset(), path.removeprefix("files/")), files={path: SVG}
            )
        ),
    )
    manifest = {
        "manifestVersion": "0.2.0",
        "ruleset": "rules.pkl",
        "definitions": ["terms.json"],
    }
    sources = {
        "source/axioval.json": json.dumps(manifest).encode(),
        "source/rules.pkl": b'amends "@mcs/RuleSets.pkl"\n',
        "source/terms.json": normal(terms),
    }

    def source(change: Callable[[dict[str, Any]], None] = lambda stated: None):
        def apply(value: dict[str, Any]) -> None:
            value["source"] = {
                "language": "pkl",
                "languageVersion": "0.32.1",
                "packageRoot": "source",
                "modules": {"rules.pkl": packages.RULESET_MEMBER, "terms.json": first},
            }
            change(value["source"])

        return apply

    good(
        "sources",
        "The sources the documents were evaluated from",
        plain(basic | sources, source()),
    )

    # What the documents say.
    spaced = json.dumps(json.loads(basic[first]), indent=1).encode()
    bad(
        "document-not-normal",
        "A document not in its normal form",
        plain(basic | {first: spaced}),
    )
    wide = contract.check(terms).document
    wide["definitions"]["org.example:terms.stated"]["tags"] = []
    bad(
        "document-with-default",
        "A document that states a default",
        plain(basic | {first: contract.canonical(wide)}),
    )
    broken = json.loads(basic[first])
    broken["unknown"] = 1
    bad(
        "document-not-conforming",
        "A document the contract refuses",
        plain(basic | {first: contract.canonical(broken)}),
    )
    moved = {
        packages.RULESET_MEMBER: basic[packages.RULESET_MEMBER],
        "normalized/definitions/0123456789abcdef.json": basic[first],
    }
    bad(
        "definition-misnamed",
        "A definition package not kept under its id's name",
        plain(moved),
    )
    bad(
        "carried-undeclared",
        "A definition package the rule set does not name",
        plain(package(ruleset(), [terms, library])),
    )
    bad(
        "neither-carried-nor-pinned",
        "A definition package neither carried nor pinned",
        plain(package(ruleset(), [])),
    )
    bad(
        "carried-not-as-pinned",
        "A carried definition package of another version than pinned",
        plain(
            package(
                ruleset(pin(library)), [definitions("org.example:library", "2.2.0")]
            )
        ),
    )
    # The metadata.
    stated(
        "kind-without-ruleset",
        "A rule set package without a rule set",
        lambda m: m["package"].update(kind="ruleset"),
        package(None, [terms]),
    )
    stated(
        "kind-with-ruleset",
        "A library with a rule set",
        lambda m: m["package"].update(kind="definitions"),
    )
    stated(
        "other-id",
        "Metadata naming another package",
        lambda m: m["package"].update(id="org.example:other"),
    )
    stated(
        "other-version",
        "Metadata naming another version",
        lambda m: m["package"].update(version="1.0.1"),
    )
    stated(
        "schema-version-not-newest",
        "A `schemaVersion` that is not the newest of the documents",
        lambda m: m["package"].update(schemaVersion="0.2.0"),
    )
    stated(
        "layout-of-later-version",
        "A later version of the archive layout",
        lambda m: m.update(formatVersion="0.9.0"),
    )
    stated(
        "other-format", "Another format", lambda m: m.update(format="org.example.zip")
    )
    stated(
        "metadata-unknown-member",
        "A member the metadata does not have",
        lambda m: m.update(note="x"),
    )
    stated(
        "metadata-missing-member",
        "Metadata without a media type",
        lambda m: m.pop("mediaType"),
    )
    twice = contract.canonical(metadata(basic)).replace(
        b'{"format"', b'{"format":"axioval.mcs","format"'
    )
    entries = members(basic) | {packages.METADATA: twice}
    bad(
        "metadata-member-twice",
        "A member stated twice in the metadata",
        archive(list(entries.items())),
    )
    # The inventory.
    stated(
        "inventory-hash",
        "A file whose hash differs",
        lambda m: m["inventory"][0].update(sha256="0" * 64),
    )
    stated(
        "inventory-size",
        "A file whose size differs",
        lambda m: m["inventory"][0].update(size=1),
    )
    stated(
        "inventory-role",
        "A file stated to be something else",
        lambda m: m["inventory"][0].update(role="file"),
    )
    stated(
        "inventory-missing",
        "A file the inventory does not list",
        lambda m: m["inventory"].pop(),
    )
    stated(
        "inventory-extra",
        "A file listed that is not there",
        lambda m: m["inventory"].append(
            {
                "path": "tests/x.json",
                "role": "test",
                "size": 0,
                "sha256": hashlib.sha256(b"").hexdigest(),
            }
        ),
    )
    stated(
        "inventory-unsorted",
        "An inventory out of order",
        lambda m: m["inventory"].reverse(),
    )
    stated(
        "inventory-twice",
        "A file listed twice",
        lambda m: m["inventory"].insert(0, m["inventory"][0]),
    )
    # Files.
    bad(
        "file-not-named",
        "A file no document names",
        plain(basic | {"files/extra.csv": b"a\n"}),
    )
    bad(
        "file-missing",
        "A named file the archive does not hold",
        plain(package(with_image(ruleset()))),
    )
    for name, title, content in (
        (
            "image-of-other-type",
            "An image that is not of its media type",
            b"\x89PNG\r\n\x1a\n",
        ),
        (
            "image-with-script",
            "An SVG with a script",
            SVG.replace(b"<path", b"<script>1</script><path"),
        ),
        (
            "image-with-handler",
            "An SVG with an event handler",
            SVG.replace(b"<path", b'<path onclick="x()"'),
        ),
        (
            "image-with-link",
            "An SVG that fetches another image",
            SVG.replace(b"<path", b'<image href="https://example.org/x.png"/><path'),
        ),
        (
            "image-with-doctype",
            "An SVG that declares a document type",
            b'<!DOCTYPE svg [<!ENTITY a "b">]>' + SVG,
        ),
    ):
        bad(
            name,
            title,
            plain(
                package(with_image(ruleset()), files={"files/images/wall.svg": content})
            ),
        )
    unknown_place = basic | {"extra/readme.txt": b"-\n"}
    bad("folder-unknown", "A folder the layout does not have", plain(unknown_place))
    bad(
        "about-other-file",
        "Another file under `about/`",
        plain(basic | {"about/install.sh": b"-\n"}),
    )
    # Tests.
    other = test() | {"expect": {"no-such-rule": {}}}
    bad(
        "test-unknown-rule",
        "A test of a rule the package does not have",
        plain(tested | {"tests/walls.json": normal(other)}),
    )
    bad(
        "test-misnamed",
        "A test not kept under its id",
        plain(package(ruleset(), files={"tests/other.json": normal(test()), **model})),
    )
    bad(
        "test-model-missing",
        "A test without its model",
        plain(package(ruleset(), files={"tests/walls.json": normal(test())})),
    )
    bad(
        "test-terrain-missing",
        "A test without its ground",
        plain({k: v for k, v in sited.items() if not k.endswith("ground.xml")}),
    )
    bad(
        "test-model-unnamed",
        "A model no test names",
        plain(tested | {"tests/models/other.ifc": b"ISO-10303-21;\n"}),
    )
    bad(
        "test-of-library",
        "A test in a library, which has no rules",
        plain(
            package(None, [terms], {"tests/walls.json": normal(test()), **model}),
            lambda m: m["package"].update(
                id="org.example:terms", version="1.0.0", kind="definitions"
            ),
        ),
    )
    # Sources.
    bad(
        "sources-unstated",
        "Sources the metadata does not state",
        plain(basic | sources),
    )
    stated("sources-missing", "Stated sources that are not there", source())
    stated(
        "sources-module-missing",
        "A document without its source",
        source(lambda s: s["modules"].pop("terms.json")),
        basic | sources,
    )
    stated(
        "sources-module-unknown",
        "A module the sources do not hold",
        source(
            lambda s: s["modules"].update({"no.pkl": s["modules"].pop("rules.pkl")})
        ),
        basic | sources,
    )
    stated(
        "sources-without-manifest",
        "Sources without the package's manifest",
        source(),
        basic | {k: v for k, v in sources.items() if not k.endswith("axioval.json")},
    )
    # The container.
    held = list(members(basic).items())
    bad(
        "zip-trailing-bytes",
        "Bytes after the end of the archive",
        archive(held, after=b"\0"),
    )
    bad("zip-leading-bytes", "Bytes before the archive", b"\0" + archive(held))
    bad("zip-comment", "An archive comment", archive(held, comment=b"hello"))
    bad("zip-truncated", "A truncated archive", archive(held)[:-30])
    bad(
        "zip-mimetype-not-first",
        "`mimetype` is not the first member",
        archive([held[1], held[0], *held[2:]]),
    )
    bad(
        "zip-mimetype-compressed",
        "`mimetype` is compressed",
        archive(held, member="mimetype", method=8),
    )
    bad(
        "zip-mimetype-other",
        "Another media type",
        archive([("mimetype", b"application/zip"), *held[1:]]),
    )
    bad(
        "zip-metadata-not-second",
        "The metadata is not the second member",
        archive([held[0], held[2], held[1], *held[3:]]),
    )
    bad(
        "zip-stored-member",
        "A member that is not compressed",
        archive(held, member=first, method=0),
    )
    bad(
        "zip-member-date",
        "A member with a date of its own",
        archive(held, member=first, date=22000),
    )
    bad(
        "zip-member-link",
        "A member that is a symbolic link",
        archive(held, member=first, attributes=(stat.S_IFLNK | 0o777) << 16),
    )
    bad(
        "zip-member-extra",
        "A member with an extra field",
        archive(held, member=first, extra=b"UT\x01\x00\x00"),
    )
    bad(
        "zip-member-encrypted",
        "A member marked as encrypted",
        archive(held, member=first, flags=1),
    )
    bad(
        "zip-member-checksum",
        "A member whose checksum differs",
        archive(held, member=first, crc=1),
    )
    bad("zip-member-twice", "Two members of one name", archive([*held, held[-1]]))
    for name, title, path in (
        ("name-parent", "A name that leaves the archive", "files/../../x.csv"),
        ("name-absolute", "An absolute name", "/files/x.csv"),
        ("name-backslash", "A name with a backslash", "files\\x.csv"),
        ("name-control", "A name with a control character", "files/x\x07.csv"),
        (
            "name-not-composed",
            "A name with a combining character that has a composed form",
            "files/a\u0308.csv",
        ),
    ):
        bad(name, title, plain(basic | {path: b"a\n"}))
    bad(
        "name-by-case-only",
        "Two names that differ only by case",
        plain(basic | {"about/README.md": b"-\n", "about/README.MD": b"-\n"}),
    )
    bad(
        "size-of-ratio",
        "A member that expands beyond a hundred times its size",
        plain(basic | {"about/README.md": bytes(2_000_000)}),
    )
    return found


def main() -> int:
    kept = [
        ("layout-0.1.0-ruleset", "A rule set in layout 0.1.0"),
        ("layout-0.1.0-definitions", "A library in layout 0.1.0"),
    ]
    listed = [
        {"id": f"archives-{name}", "title": title, "valid": True}
        for name, title in kept
    ]
    names = {f"{name}.mcs" for name, _ in kept}
    for name, (title, content, refused_by) in cases().items():
        (FOLDER / f"{name}.mcs").write_bytes(content)
        names.add(f"{name}.mcs")
        entry = {"id": f"archives-{name}", "title": title, "valid": refused_by is None}
        listed.append(entry | ({"refusedBy": refused_by} if refused_by else {}))
    for file in FOLDER.glob("*.mcs"):
        if file.name not in names:
            file.unlink()
    for entry in listed:
        file = FOLDER / f"{entry['id'].removeprefix('archives-')}.mcs"
        entry["file"] = f"archives/{file.name}"
        entry["sha256"] = hashlib.sha256(file.read_bytes()).hexdigest()
    about = "Archives an engine must read or refuse, as files. `scripts/archive_cases.py` writes them."
    text_ = conformance.render({"about": about, "cases": listed})
    (conformance.CASES / "archives.json").write_text(text_ + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
