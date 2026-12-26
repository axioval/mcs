# Installed template library example

A rule made from a template of `examples/template-library`, which this package
does not carry.

- `definitions.pkl` holds the words it does carry: a wall and whether it is
  external.
- `ruleset.pkl` pins the library by id, version and digest, so the rule means
  the same wherever it runs.

Whoever packs or runs it needs the library at hand:

```bash
python3 scripts/mcs.py pack examples/template-library library.mcs
python3 scripts/mcs.py pack examples/installed-library rules.mcs \
  --definitions library.mcs
axioval test rules.mcs --definitions library.mcs
```

Without the library, or with another version of it, the package is refused. When
the library changes, its new version and digest go into `ruleset.pkl`.

It is a teaching example, not a rule for production.
