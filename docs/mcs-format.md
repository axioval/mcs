# MCS container format

An `.mcs` file is a rule package in one file: the documents, the files they
name, the tests, and if the author wants, the sources. It holds data and no
programs.

This page describes layout **0.2.0**. Its metadata is specified part by part in
the [reference](reference/archive.md).

## What is in it

| Path | Holds |
| --- | --- |
| `mimetype` | `application/vnd.axioval.mcs+zip`, without a line break; always first |
| `META-INF/mcs.json` | the metadata: which package this is, and every other file with its size and SHA-256; always second |
| `normalized/ruleset.json` | the rule set; a library has none |
| `normalized/definitions/<name>.json` | each definition package carried, named by the first 16 hexadecimal digits of the SHA-256 of its id |
| `files/<path>` | each file a document names: images and table files |
| `about/` | readme, licence and notices |
| `tests/<id>.json`, `tests/<folder>/<file>` | the tests and their files: models, terrain, zones, scans |
| `source/` | optional: what the documents were evaluated from |

The documents are the package. They are stored in their
[normal form](package-contract.md#normal-form-and-digest), so the SHA-256 in the
metadata is the digest a definition package is pinned by. Tools read them and
need no Pkl.

Sources come along when a package was written in Pkl, so that anyone can
evaluate them again and compare. They are never needed to use a package.

## One package, one layout

A ZIP file can be ambiguous: two programs may see different files in it. An MCS
archive has exactly one layout, and a reader refuses everything else before it
writes anything:

- `mimetype` is stored, every other member is compressed with DEFLATE;
- members lie one after another without gaps, extra fields, comments,
  encryption or data after the end;
- every member has the date 1980-01-01 and is a regular file;
- names are relative, use `/`, contain no `.` or `..` parts, no backslash and no
  control character, are in Unicode NFC and at most 240 characters long, and no
  two differ only by case;
- every file is listed in the metadata, and everything listed is there;
- every file under `files/` and every file of a test is named by a document, and
  every one that is named is there.

| Limit | Value |
| --- | --- |
| files | 512 |
| one file | 10,000,000 bytes |
| all files, compressed or not | 64 MiB |
| metadata | 256 KiB |
| compression of one file | 100 to 1 |

The same tool writes the same package to the same bytes. Two tools may compress
differently; the digests of the documents are the same.

## Commands

??? example "Write, look into and verify an archive"
    ```bash
    python3 mcs.pyz pack my-rules my-rules.mcs
    python3 mcs.pyz inspect my-rules.mcs
    python3 mcs.pyz verify my-rules.mcs
    ```

`pack` evaluates the package, has an engine check what it means, runs its tests
and only then writes the file. `inspect` prints the metadata as stated and
certifies nothing. `verify` has the engine check the archive, runs the tests and
evaluates the sources again. A rule set that pins a library it does not carry
needs it at hand: `--definitions library.mcs`.

The engine is the program `axioval`. It also reads and writes archives by
itself: `axioval check --ruleset my-rules.mcs --model building.ifc` checks a
model, and `axioval export --profile mcs` makes an archive of JSON documents.

!!! warning
    Verify an archive from a source you do not control before you install it. A
    valid archive says what is in it, not who wrote it.

## Layout 0.1.0

Archives of the first layout always carried their Pkl sources, and named the
files of a package by their place among them. Readers of 0.2.0 read them too.
Packing a package again writes the new layout.
