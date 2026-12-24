"""The component canon: what each dish is made of, in visible terms.

A record's `components` column is the dish as a short ordered list of its
parts, each with the look it has on the plate:

    D: little ear-shaped orecchiette, each piece with a thumb-pressed hollow
    and a slightly domed back; D: dark green turnip tops, wilted and glossy,
    tossed through the pasta; G: thin red chili rings scattered on top

`D` is a DEFINING part (the dish is not this dish without it), `G` a GARNISH.
The planner drafts the list, the director reviews it once, and from then on
it is the user's canon, like the voice line (factory rule 7: the culinary
canon is the user's authority).

One list serves both sides of the pipeline, so they can never disagree:

- the dish prompt is the list, in order, under the series style (prompt
  assembled by code — tune v4 of 2026-12-20 showed that describing a dish
  component by component keeps it composed, where a photoreal prompt let it
  collapse into its dominant ingredient);
- the judge's brief is the same list split by tier: a missing or wrong
  DEFINING part is a RETRY, a missing GARNISH part is a PASS with a note
  (`pipeline/judge.py`).

The review of a draft happens on a line-per-component file
(`scripts/canon.py`): readable and editable in any editor, and its git diff
is the record of the director's corrections.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from pipeline import settings

DEFINING = "defining"
GARNISH = "garnish"
TAGS = {"D": DEFINING, "G": GARNISH}  # the column's tags, as the canon writes them
TAG_OF = {DEFINING: "D", GARNISH: "G"}

# Prompts and briefs stay positive (factory rule 1): a part is what is on the
# plate, never what is left out — negations belong to the negative_prompt.
NEGATION = re.compile(r"\b(no|without|not)\b", re.IGNORECASE)
ITEM = re.compile(r"\s*([DG])\s*:\s*(.+?)\s*$", re.IGNORECASE)


class CanonError(ValueError):
    """A record's components don't parse: the message says which entry and why."""


@dataclass(frozen=True)
class Component:
    """One part of the dish: its tier and its look."""
    tier: str  # DEFINING or GARNISH
    look: str  # the look, as the canon words it: a noun phrase


def parse_components(text: str) -> list[Component]:
    """The canon column's text as components, in order. Raises CanonError."""
    components, seen = [], set()
    for entry in text.split(";"):
        entry = entry.strip()
        if not entry:
            continue
        match = ITEM.match(entry)
        if not match:
            raise CanonError(f"each component starts with \"D:\" or \"G:\", got: {entry!r}")
        tier, look = TAGS[match[1].upper()], match[2]
        if NEGATION.search(look):
            raise CanonError(f"a component says what IS on the plate, not what isn't: {entry!r}")
        key = look.lower()
        if key in seen:
            raise CanonError(f"the same component is listed twice: {look!r}")
        seen.add(key)
        components.append(Component(tier, look))
    if not any(c.tier == DEFINING for c in components):
        raise CanonError("the canon needs at least one defining component (D:)")
    return components


def format_components(components: list[Component]) -> str:
    """The components as the canon column writes them."""
    return "; ".join(f"{TAG_OF[c.tier]}: {c.look}" for c in components)


def canon_for(record: dict) -> list[Component]:
    """The record's component canon. A record without one is not ready for the pipeline."""
    text = (record.get("components") or "").strip()
    if not text:
        raise CanonError(f"record {record['id']} has no component canon (scripts/canon.py)")
    try:
        return parse_components(text)
    except CanonError as error:
        raise CanonError(f"record {record['id']}: {error}") from error


def tiers(record: dict) -> dict[str, list[str]]:
    """The judge's two-level checklist of a record: defining looks, garnish looks."""
    components = canon_for(record)
    return {
        DEFINING: [c.look for c in components if c.tier == DEFINING],
        GARNISH: [c.look for c in components if c.tier == GARNISH],
    }


def dish_prompt_for(record: dict) -> str:
    """The dish prompt: the series style, then the canon component by component,
    then the scene. Assembled, not written: the canon is the contract."""
    gloss = "; ".join(component.look for component in canon_for(record))
    return f"{settings.STYLE_PREFIX}. The dish, component by component: {gloss}. {settings.SCENE_SUFFIX}"


# --- the review file: one block per record, one line per component -------------------------


def component_lines(components: list[Component]) -> list[str]:
    """One line per component, as the review file shows them."""
    return [f"{TAG_OF[c.tier]}: {c.look}" for c in components]


def review_block(record: dict, component_lines: list[str], note: str = "") -> list[str]:
    """The lines of one record in the review file: a heading, the record's own
    facts to check against, then the component lines as given."""
    lines = [f"## {record['id']} · {record['recipe']} ({record['region']}, {record['course']})"]
    if note:
        lines.append(f"> {note}")
    lines.append(f"> key ingredients: {record['key_ingredients']}")
    lines.append(f"> plating: {record['plating']}")
    return lines + component_lines


def read_review(text: str) -> dict[str, str]:
    """The review file back: record id -> its components as the canon column's text.
    Only "## <id>" and "D:" / "G:" lines are read; everything else is context."""
    blocks: dict[str, list[str]] = {}
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            current = line[3:].split()[0]
            blocks[current] = []
        elif current and (match := ITEM.match(line)):
            blocks[current].append(f"{match[1].upper()}: {match[2]}")
    return {rid: "; ".join(entries) for rid, entries in blocks.items()}


def raw_fields(line: str) -> list[str]:
    """A CSV line split into its fields, each as the raw text it was written
    with (quotes included), so a line can be rebuilt byte for byte."""
    fields, current, quoted = [], [], False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == '"' and quoted and line[i + 1 : i + 2] == '"':  # a quote inside a quoted field
            current.append('""')
            i += 2
            continue
        if ch == '"':
            quoted = not quoted
        elif ch == "," and not quoted:
            fields.append("".join(current))
            current = []
            i += 1
            continue
        current.append(ch)
        i += 1
    fields.append("".join(current))
    return fields


def apply_to_csv(csv_path: Path, components_by_id: dict[str, list[Component]]) -> int:
    """Write the `components` column of the records file, leaving every other
    byte of the file as it is. Returns the number of records written."""
    raw = open(csv_path, newline="").read()
    lines = raw.split("\n")
    header = raw_fields(lines[0])
    if not header or header[-1] != "components":
        raise CanonError(f"{csv_path.name} has no components column at its end to write into")
    written = 0
    for index, line in enumerate(lines):
        if index == 0 or not line:
            continue
        fields = raw_fields(line)
        if len(fields) != len(header):
            raise CanonError(f"line {index + 1}: {len(fields)} fields, the header has {len(header)}")
        components = components_by_id.get(fields[0])
        if components is None:
            continue
        value = format_components(components)
        fields[-1] = f'"{value}"' if ";" in value or not value.isascii() else value
        lines[index] = ",".join(fields)
        written += 1
    if written:
        csv_path.write_text("\n".join(lines), newline="")
    return written
