# SPDX-License-Identifier: AGPL-3.0-or-later
"""The reference pages of the documentation, written from the contract.

A page of `docs/reference/` holds a line `<!-- reference: NAME -->` for every
part it shows: a Pkl module of the format (`Selectors`), a registry (`checks`,
`values`, `members`, `relationships`), or the schema of a file (`manifest`,
`archive`). The documentation build puts the text in its place, in the language
of the page. `contract/mcs.schema.de.json` holds the schemas' German texts, by
the English ones.
"""

from __future__ import annotations

import json
import re
from typing import Any

if __package__:
    from . import contract, pkl_schema
else:
    import pkl_schema

    import contract

MARKER = re.compile(r"^<!-- reference: (\w+) -->$", re.MULTILINE)
SCHEMAS = ("mcs.schema.json", "manifest.schema.json", "archive.schema.json")
WORDS: dict[str, dict[str, str]] = {
    "en": {
        "all": "all of the entries",
        "also": "one of",
        "and": "and",
        "at": "at",
        "by": "with",
        "column": "Column",
        "default": "Default",
        "derived": "Derived",
        "distinct": "distinct",
        "entry": "Entry",
        "field": "Field",
        "fields": "Fields of a member",
        "from": "from",
        "id": "the key is the entry's `{}`",
        "kind": "Kind",
        "least": "at least {}",
        "above": "above {}",
        "list": "list of {}",
        "map": "map to {}",
        "meaning": "Meaning",
        "member": "Member",
        "name": "Name",
        "needs": "needs",
        "none": "takes no parameters",
        "optional": "optional",
        "parameter": "Parameter",
        "parameters": "{} parameters",
        "one": "1 parameter",
        "required": "required",
        "since": "Since format version {}.",
        "some": "not empty",
        "type": "Type",
        "unique": "no two of one `{}`",
        "unit": "in",
        "grades": "Reports how far a value misses its bound, which `severityBands` can grade.",
        "authored": "Takes parameters of the template's own, which its expressions read.",
        "source": "About a whole model.",
        "project": "About all models together.",
        "oneOf": "Stated in one of these ways: {}.",
        "perObject": "may be computed per object",
        "text": "the text of an expression",
        "or": "or",
    },
    "de": {
        "all": "alle Einträge",
        "also": "eins von",
        "and": "und",
        "at": "ab",
        "by": "mit",
        "column": "Spalte",
        "default": "Vorgabe",
        "derived": "Abgeleitet",
        "distinct": "verschieden",
        "entry": "Eintrag",
        "field": "Feld",
        "fields": "Felder eines Elements",
        "from": "aus",
        "id": "der Schlüssel ist `{}` des Eintrags",
        "kind": "Art",
        "least": "mindestens {}",
        "above": "über {}",
        "list": "Liste von {}",
        "map": "Zuordnung zu {}",
        "meaning": "Bedeutung",
        "member": "Angabe",
        "name": "Name",
        "needs": "braucht",
        "none": "nimmt keine Parameter",
        "optional": "optional",
        "parameter": "Parameter",
        "parameters": "{} Parameter",
        "one": "1 Parameter",
        "required": "Pflicht",
        "since": "Seit Formatversion {}.",
        "some": "nicht leer",
        "type": "Typ",
        "unique": "`{}` nie doppelt",
        "unit": "in",
        "grades": "Nennt, wie weit ein Wert seine Grenze verfehlt; `severityBands` kann das abstufen.",
        "authored": "Nimmt eigene Parameter der Vorlage, die ihre Ausdrücke lesen.",
        "source": "Über ein ganzes Modell.",
        "project": "Über alle Modelle zusammen.",
        "oneOf": "Auf eine dieser Weisen angegeben: {}.",
        "perObject": "je Objekt berechenbar",
        "text": "der Text eines Ausdrucks",
        "or": "oder",
    },
}


class Pages:
    """Writes the parts of the reference in one language."""

    def __init__(self, language: str) -> None:
        self.language = language
        self.words = WORDS[language]
        self.german = contract.read("mcs.schema.de.json") if language == "de" else {}
        self.types = contract.read("mcs.schema.json")["$defs"]

    def text(self, english: str) -> str:
        """A text of the schemas in the page's language."""
        return english if self.language == "en" else self.german[english]

    def said(self, entry: dict[str, Any], key: str = "help") -> str:
        """A text of a registry in the page's language."""
        return entry.get(key, {}).get(self.language, "")

    # The format -------------------------------------------------------------

    def module(self, name: str) -> str:
        return "\n\n".join(self.declared(part) for part in pkl_schema.MODULES[name])

    def declared(self, name: str) -> str:
        part = self.types[name]
        lines = [
            f"### `{name}` {{ #{name.lower()} }}",
            paragraphs(self.text(part["description"])),
        ]
        if "x-since" in part:
            lines.append(self.since(part))
        forms = [form for form in part.get("oneOf", part.get("anyOf", ()))]
        if forms and all("const" in form for form in forms):
            lines.append(self.names(forms))
        elif forms and all("$ref" in form for form in forms):
            lines.append("".join(f"- {self.type(form)}\n" for form in forms).rstrip())
        elif forms:
            lines += [self.form(name, form) for form in forms]
        elif "properties" in part:
            lines.append(self.members(part))
        elif "pattern" in part and part["pattern"] != r"\S":
            lines.append(f"`{part['pattern']}`")
        return "\n\n".join(lines)

    def since(self, part: dict[str, Any]) -> str:
        return f"*{self.words['since'].format(part['x-since'])}*"

    def names(self, forms: list[dict[str, Any]]) -> str:
        """A set of names: one line, or one entry for each that says more."""
        if not any("description" in form for form in forms):
            return ", ".join(f"`{form['const']}`" for form in forms) + "."
        lines = []
        for form in forms:
            text = (
                f": {cell(self.text(form['description']))}"
                if "description" in form
                else ""
            )
            since = f" {self.since(form)}" if "x-since" in form else ""
            lines.append(f"- `{form['const']}`{text}{since}")
        return "\n".join(lines)

    def form(self, name: str, form: dict[str, Any]) -> str:
        tag, member = pkl_schema.tag_of(form), pkl_schema.tag_name(form)
        anchor = f"{name}-{tag}".lower()
        lines = [
            f"#### `{tag}` {{ #{anchor} }}",
            paragraphs(self.text(form["description"])),
        ]
        if "x-since" in form:
            lines.append(self.since(form))
        rest = {
            k: v for k, v in form["properties"].items() if k not in (member, "label")
        }
        if rest:
            lines.append(self.members({**form, "properties": rest}))
        return "\n\n".join(lines)

    def members(self, part: dict[str, Any]) -> str:
        required = part.get("required", ())
        rows = []
        for name in sorted(part["properties"], key=lambda name: name not in required):
            stated = part["properties"][name]
            text = (
                cell(self.text(stated["description"]))
                if "description" in stated
                else ""
            )
            if "x-since" in stated:
                text += f" {self.since(stated)}"
            if name in required:
                rest = self.words["required"]
            elif "default" in stated:
                rest = f"`{json.dumps(stated['default'], ensure_ascii=False)}`"
            else:
                rest = self.words["optional"]
            rows.append((f"`{name}`", self.type(stated), rest, text.strip()))
        words = self.words
        return table(
            (words["member"], words["type"], words["default"], words["meaning"]), rows
        )

    def type(self, part: dict[str, Any]) -> str:
        choices = [
            c for c in part.get("anyOf", part.get("oneOf", ())) if c != {"type": "null"}
        ]
        if choices:
            return f" {self.words['or']} ".join(self.type(choice) for choice in choices)
        if "$ref" in part:
            name = part["$ref"].rsplit("/", 1)[1]
            return f"[`{name}`]({self.place(name)})"
        if "const" in part:
            return f"`{json.dumps(part['const'])}`"
        kind = part["type"]
        kind = next(k for k in kind if k != "null") if type(kind) is list else kind
        if kind == "array":
            limits = [self.words["some"]] if part.get("minItems") else []
            limits += [self.words["distinct"]] if part.get("uniqueItems") else []
            if by := part.get("x-unique-by"):
                limits.append(self.words["unique"].format(by))
            return self.limited(
                self.words["list"].format(self.type(part["items"])), limits
            )
        if kind == "object":
            limits = [self.words["some"]] if part.get("minProperties") else []
            if by := part.get("x-keyed-by"):
                limits.append(self.words["id"].format(by))
            entries = self.type(part["additionalProperties"])
            return self.limited(self.words["map"].format(entries), limits)
        limits = [
            self.words[word].format(part[key])
            for key, word in (("minimum", "least"), ("exclusiveMinimum", "above"))
            if key in part
        ]
        return self.limited(kind, limits)

    @staticmethod
    def limited(text: str, limits: list[str]) -> str:
        return f"{text} ({', '.join(limits)})" if limits else text

    def place(self, name: str) -> str:
        """Where the reference has a type: on this page, or in another file's schema."""
        return f"#{name.lower()}"

    def file(self, name: str) -> str:
        """The schema of a file of its own, with the types only it has."""
        schema = contract.read(f"{name}.schema.json")
        types, self.types = self.types, schema["$defs"]
        try:
            parts = [
                self.members(schema),
                *(self.declared(part) for part in schema["$defs"]),
            ]
        finally:
            self.types = types
        return "\n\n".join(parts)

    # The registries ----------------------------------------------------------

    def checks(self) -> str:
        parts = []
        for check in contract.read("checks.json")["checks"]:
            notes = [
                self.words[word]
                for key, word in (
                    ("gradesDeviation", "grades"),
                    ("takesAuthoredParameters", "authored"),
                )
                if check.get(key)
            ]
            rows = [
                (
                    f"`{p['name']}`",
                    self.parameter_kind(p),
                    self.words["required"] if p["required"] else self.words["optional"],
                    self.meaning(p),
                )
                for p in check["parameters"]
            ]
            parts.append(
                self.entry(
                    check["id"].rsplit(".", 1)[1], check, notes, rows, check["id"]
                )
            )
        return "\n\n".join(parts)

    def parameter_kind(self, parameter: dict[str, Any]) -> str:
        kind = parameter["kind"]
        columns = parameter.get("columns", ())
        if columns:
            stated = ", ".join(
                f"`{c['id']}`" + ("" if c["required"] else "?") for c in columns
            )
            return f"`{kind}`: {stated}"
        return f"`{kind}`"

    def meaning(self, parameter: dict[str, Any]) -> str:
        notes = [
            self.words[word]
            for key, word in (("perObject", "perObject"), ("expressionText", "text"))
            if parameter.get(key)
        ]
        text = cell(self.said(parameter))
        if notes:
            text += f" ({', '.join(notes)})"
        return text + (f" {self.since(parameter)}" if "x-since" in parameter else "")

    def measured(self, section: str) -> str:
        parts = []
        for entry in contract.read("measured.json")[section]:
            notes = [self.words[entry["subject"]]] if "subject" in entry else []
            if entry.get("unit", "1") != "1":
                notes.insert(0, f"{self.words['unit']} `{entry['unit']}`")
            if ways := entry.get("oneOf"):
                stated = [
                    f" {self.words['and']} ".join(f"`{n}`" for n in way) for way in ways
                ]
                notes.append(self.words["oneOf"].format("; ".join(stated)))
            rows = [
                (
                    f"`{p['name']}`",
                    self.measured_kind(p["kind"], p.get("unit")),
                    self.stated(p),
                    self.meaning(p),
                )
                for p in entry["parameters"]
            ]
            fields = [
                (f"`{f['name']}`", self.measured_kind(f["kind"]), cell(self.said(f)))
                for f in entry.get("fields", ())
            ]
            parts.append(self.entry(entry["name"], entry, notes, rows, None, fields))
        return "\n\n".join(parts)

    def stated(self, parameter: dict[str, Any]) -> str:
        if parameter["required"]:
            return self.words["required"]
        return (
            f"`{parameter['default']}`"
            if "default" in parameter
            else self.words["optional"]
        )

    @staticmethod
    def measured_kind(kind: dict[str, Any], unit: str | None = None) -> str:
        if options := kind.get("options"):
            return ", ".join(f"`{option}`" for option in options)
        dimension = f" ({kind['dimension']})" if "dimension" in kind else ""
        if unit:
            dimension = f" (`{unit}`)"
        return f"`{kind['type']}`{dimension}"

    def entry(
        self,
        name: str,
        entry: dict[str, Any],
        notes: list[str],
        rows: list[tuple[str, ...]],
        code: str | None,
        fields: list[tuple[str, ...]] | None = None,
    ) -> str:
        """One check, measured value or member list, its parameters folded."""
        words = self.words
        lines = [f"### `{name}` {{ #{name.lower()} }}"]
        shown = f"**{self.said(entry, 'label')}**" + (f" (`{code}`)" if code else "")
        lines += [shown, paragraphs(self.said(entry))]
        sentences = [
            note[0].upper() + note[1:] + ("" if note.endswith(".") else ".")
            for note in notes
        ]
        if sentences:
            lines.append(" ".join(sentences))
        if "x-since" in entry:
            lines.append(self.since(entry))
        if fields:
            head = (words["field"], words["type"], words["meaning"])
            lines.append(folded(words["fields"], table(head, fields)))
        if rows:
            head = (
                words["parameter"],
                words["type"],
                words["default"],
                words["meaning"],
            )
            title = (
                words["one"]
                if len(rows) == 1
                else words["parameters"].format(len(rows))
            )
            lines.append(folded(title, table(head, rows)))
        return "\n\n".join(lines)

    def relationships(self) -> str:
        stated = contract.read("relationships.json")
        rows = [
            (f"`{entry['id']}`", self.said(entry, "label"), cell(self.said(entry)))
            for entry in stated["kinds"]
        ]
        words = self.words
        lines = [table((words["name"], words["entry"], words["meaning"]), rows)]
        for entry in stated["derived"]:
            parameters = [
                (f"`{p['name']}`", f"`{p['default']}`", cell(self.said(p)))
                for p in entry.get("parameters", ())
            ]
            name = entry["id"].rsplit(".", 1)[1]
            lines += [
                f"### `{entry['id']}` {{ #{name} }}",
                f"**{self.said(entry, 'label')}**",
                paragraphs(self.said(entry)),
            ]
            if parameters:
                lines.append(
                    table(
                        (words["parameter"], words["default"], words["meaning"]),
                        parameters,
                    )
                )
        return "\n\n".join(lines)

    def part(self, name: str) -> str:
        if name in pkl_schema.MODULES:
            return self.module(name)
        if name in ("values", "members"):
            return self.measured(name)
        if name in ("manifest", "archive"):
            return self.file(name)
        return {"checks": self.checks, "relationships": self.relationships}[name]()


def paragraphs(text: str) -> str:
    return "\n\n".join(without_dashes(text).split("\n"))


def cell(text: str) -> str:
    """Text on one line of a table."""
    return re.sub(r"\s+", " ", without_dashes(text)).replace("|", "\\|")


def without_dashes(text: str) -> str:
    # The site has neither en nor em dashes.
    return text.replace(" \u2013 ", ", ").replace("\u2013", "-").replace("\u2014", ",")


def table(head: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    lines = [f"| {' | '.join(head)} |", f"| {' | '.join('---' for _ in head)} |"]
    return "\n".join(lines + [f"| {' | '.join(row)} |" for row in rows])


def folded(title: str, text: str) -> str:
    inner = "\n".join(f"    {line}".rstrip() for line in text.split("\n"))
    return f'??? abstract "{title}"\n\n{inner}'


def filled(page: str, language: str) -> str:
    """A page with every part of the reference in its place."""
    pages = Pages(language)
    return MARKER.sub(lambda match: pages.part(match.group(1)), page)


def texts() -> list[str]:
    """Every English text of the schemas once, in order."""
    found: dict[str, None] = {}

    def note(node: Any) -> None:
        if type(node) is dict:
            if type(node.get("description")) is str:
                found.setdefault(node["description"])
            for value in node.values():
                note(value)
        elif type(node) is list:
            for value in node:
                note(value)

    for name in SCHEMAS:
        note(contract.read(name))
    return list(found)
