"""The component canon: the planner's draft, the director's review, the records file.

The canon is the user's authority (factory rule 7), so it never reaches the
pipeline unreviewed. Three steps:

    uv run python scripts/canon.py draft   # the planner proposes a canon for every record that has none
    uv run python scripts/canon.py check   # the review file: what parses, what doesn't, what's missing
    uv run python scripts/canon.py apply   # the reviewed canon -> the `components` column of the records file

`draft` costs cents (one planner call per record) and is resumable: run it
again and it only drafts what is still missing. Records whose canon is already
in the records file (the three of the tune rounds) are copied into the review
file, so the whole canon is reviewed in one place.

The review file is data/components_review.md: one block per record, one line
per component, tagged `D:` (defining: missing or plainly wrong is a RETRY) or
`G:` (garnish: missing is a PASS with a note). The director edits the D:/G:
lines, changes a tag, deletes or adds lines; the file's git diff is the record
of the review.
"""

import asyncio
import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

from pipeline import settings
from pipeline.canon import (
    CanonError,
    apply_to_csv,
    canon_for,
    component_lines,
    format_components,
    parse_components,
    read_review,
    review_block,
)
from pipeline.judge import ride_out_overloads
from pipeline.planner import make_canon_drafter

RECORDS = settings.ROOT / "data" / "recipes_100.csv"
REVIEW = settings.ROOT / "data" / "components_review.md"
CONCURRENCY = 4  # planner calls in flight: enough to cross a 529 window, few enough not to cause one
LONG_LOOK_WORDS = 20  # a component line longer than this is flagged for the review, not refused

HEADER = """# Component canon: review file

One block per recipe: the record's own facts to check against, then the dish as its parts.

`D:` is a DEFINING part. The judge rejects an image where it is missing or plainly wrong.
`G:` is a GARNISH part. Its absence is a PASS with a note.

Every line is used verbatim twice: in the dish prompt (all the lines, in
order) and in the judge's brief (split by tag). To review a block: edit a
line, change its tag, delete it, add one. When the whole file reads right:

    uv run python scripts/canon.py check    # every block must parse
    uv run python scripts/canon.py apply    # writes the `components` column of data/recipes_100.csv

Drafted by the planner on {date}. Blocks marked "approved in tune v4" were
rendered and judged on 2026-12-20: their tiers are the director's, the wording
is worth one more look.
"""


def load_records() -> list[dict]:
    with open(RECORDS, newline="") as f:
        return list(csv.DictReader(f))


def review_file() -> dict[str, str]:
    """The review file as it stands: record id -> its component lines as the canon column's text."""
    return read_review(REVIEW.read_text()) if REVIEW.exists() else {}


def as_lines(raw: str) -> list[str]:
    """A block's component text back as the lines of the review file."""
    return [entry.strip() for entry in raw.split(";") if entry.strip()]


def write_review(records: list[dict], blocks: dict[str, tuple[str, str]]) -> None:
    """The review file, whole. blocks: record id -> (component text, note)."""
    drafted_on = f"{datetime.now(timezone.utc):%Y-%m-%d}"
    lines = [HEADER.format(date=drafted_on)]
    for record in records:
        raw, note = blocks.get(record["id"], ("", ""))
        component = as_lines(raw) if raw else ["> (no draft yet: run `draft` again)"]
        lines += review_block(record, component, note) + [""]
    temporary = REVIEW.with_suffix(".tmp")
    temporary.write_text("\n".join(lines))
    temporary.replace(REVIEW)


def record_text(record: dict) -> str:
    return (
        f"recipe: {record['recipe']}\n"
        f"region: {record['region']}\n"
        f"course: {record['course']}\n"
        f"key ingredients: {record['key_ingredients']}\n"
        f"plating: {record['plating']}"
    )


async def draft_record(record: dict) -> str:
    """The planner's proposal for one record, as the canon column's text."""
    drafter = make_canon_drafter()
    call = await ride_out_overloads(lambda: drafter.run(record_text(record)))
    return format_components(parse_components(call.run.output.components))


async def draft(records: list[dict], blocks: dict[str, tuple[str, str]]) -> None:
    """Draft the canon of every record that has none, a few at a time. The
    review file is rewritten as each draft arrives: a crash loses nothing."""
    todo = [record for record in records if record["id"] not in blocks]
    print(f"{len(blocks)} canon already in the review file, {len(todo)} to draft", flush=True)
    if not todo:
        return
    gates = asyncio.Semaphore(CONCURRENCY)
    pen = asyncio.Lock()  # one writer of the review file at a time
    drafted = 0

    async def one(record: dict) -> None:
        nonlocal drafted
        async with gates:
            try:
                raw = await draft_record(record)
            except Exception as error:  # the record stays undrafted: `draft` again picks it up
                print(f"{record['id']} {record['recipe']}: NOT drafted "
                      f"({type(error).__name__}: {str(error)[:160]})", flush=True)
                return
        async with pen:
            blocks[record["id"]] = (raw, "")
            drafted += 1
            write_review(records, blocks)
            print(f"[{drafted}/{len(todo)}] {record['id']} {record['recipe']}: {raw}", flush=True)

    await asyncio.gather(*(one(record) for record in todo))


def check(records: list[dict], blocks: dict[str, tuple[str, str]]) -> list[str]:
    """Why the review file isn't ready to apply: one line per problem."""
    problems = []
    for record in records:
        raw = blocks.get(record["id"], ("", ""))[0]
        if not raw:
            problems.append(f"{record['id']} {record['recipe']}: no block in the review file")
            continue
        try:
            components = parse_components(raw)
        except CanonError as error:
            problems.append(f"{record['id']} {record['recipe']}: {error}")
            continue
        for component in components:
            if len(component.look.split()) > LONG_LOOK_WORDS:
                problems.append(f"{record['id']} {record['recipe']}: a long line to shorten: {component.look}")
    return problems


def main(step: str) -> None:
    records = load_records()
    blocks = {rid: (raw, "") for rid, raw in review_file().items()}
    if step == "draft":
        for record in records:  # a canon already in the records file joins the review
            if record["id"] not in blocks and record["components"]:
                blocks[record["id"]] = (
                    format_components(canon_for(record)),
                    "approved in tune v4 (2026-12-20)",
                )
        asyncio.run(draft(records, blocks))
    elif step == "check":
        problems = check(records, blocks)
        reviewed = sum(1 for record in records if blocks.get(record["id"], ("", ""))[0])
        print(f"review file: {REVIEW}\n{reviewed}/{len(records)} records have a block")
        if problems:
            print(f"\n{len(problems)} to fix before `apply`:")
            for problem in problems:
                print(f"  {problem}")
            raise SystemExit(1)
        print("every block parses: ready to `apply`")
    elif step == "apply":
        problems = check(records, blocks)
        if problems:
            print(f"The review file isn't ready: {len(problems)} problems. `check` lists them.")
            raise SystemExit(1)
        written = apply_to_csv(RECORDS, {rid: parse_components(raw) for rid, (raw, _) in blocks.items()})
        print(f"components column written for {written} records of {RECORDS.name}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
