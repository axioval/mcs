# Conformance cases

What a reader of rule packages must accept and refuse. An implementation that
decides every case as stated, and finds the stated digests, reads the format.

- `bases.json` holds a few packages: a rule set, the definition packages given
  with it, and the files they name, in Base64.
- Every other file holds cases of one topic. A case takes a `base` and applies
  `change`, a JSON Patch ([RFC 6902](https://www.rfc-editor.org/rfc/rfc6902))
  of `add`, `replace` and `remove`, to `{"ruleset": …, "definitions": […]}`.
  `files` replaces the files of the base.
  A definition package with `mappings` is supplied with the models, after what the
  others declare and in the order given.
- `archives.json` lists `.mcs` files in `archives/`.

A valid case states the format version it `needs` and the `digests` of its
documents, the rule set first. A refused one states in `refusedBy` what it takes
to refuse it:

| `refusedBy` | Refused by |
| --- | --- |
| `structure` | the schema in `contract/` |
| `names` | the registries in `contract/` |
| `meaning` | an engine that knows the checks |
| `archive` | reading the package as an `.mcs` archive, with its files |

The `title` of a refused case says what is wrong with it. A reader need not use
the same words.

`scripts/conformance.py` checks what the contract alone decides, and fills in
versions and digests with `--write`. `scripts/archive_cases.py` writes the
archives. The engine runs all of it.
