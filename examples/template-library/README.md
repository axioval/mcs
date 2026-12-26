# Template library example

Two rule templates, published without a rule set: a library. Its `axioval.json`
names no `ruleset`.

`examples/installed-library` uses it without carrying it. Its version and digest,
by which a rule set pins it, are printed by:

```bash
python3 scripts/mcs.py check examples/template-library
```

It is a teaching example, not a library for production.
