"""The component canon, in plain code.

The canon is one list per record that feeds both the dish prompt and the
judge's two-level brief. What makes that true is code, checked here against
the real records file: how the column parses, what it refuses, the prompt it
assembles, and the review file the director edits.
"""

import csv

import pytest

from pipeline import settings
from pipeline.canon import (
    DEFINING,
    GARNISH,
    CanonError,
    Component,
    apply_to_csv,
    canon_for,
    component_lines,
    dish_prompt_for,
    format_components,
    parse_components,
    raw_fields,
    read_review,
    review_block,
    tiers,
)

APPROVED = {"041", "053", "095"}  # the canon of the tune rounds of 2026-12-20


def rows(text: str) -> list[dict]:
    return list(csv.DictReader(text.splitlines()))


def records_file() -> str:
    return open(settings.ROOT / "data" / "recipes_100.csv", newline="").read()


# --- the column --------------------------------------------------------------------------


def test_the_column_parses_in_order_with_its_tiers():
    text = "D: golden shortcrust pastry; g: a dusting of icing sugar ; D:  pine nuts "

    components = parse_components(text)

    assert components == [
        Component(DEFINING, "golden shortcrust pastry"),
        Component(GARNISH, "a dusting of icing sugar"),
        Component(DEFINING, "pine nuts"),
    ]


def test_writing_the_components_back_gives_the_column():
    text = "D: little ear-shaped orecchiette; D: dark green turnip tops; G: thin red chili rings"

    assert format_components(parse_components(text)) == text


@pytest.mark.parametrize(
    "text, why",
    [
        ("", "at least one defining"),
        ("golden pastry; pine nuts", 'starts with "D:" or "G:"'),
        ("D: ", 'starts with "D:" or "G:"'),
        ("G: a dusting of sugar", "at least one defining"),
        ("D: a tart without pine nuts", "not what isn't"),
        ("D: no cream sauce; D: pasta", "not what isn't"),
        ("D: pine nuts; D: Pine Nuts", "listed twice"),
    ],
)
def test_what_the_column_refuses(text, why):
    with pytest.raises(CanonError, match=why):
        parse_components(text)


def test_one_defining_part_is_a_canon():
    assert parse_components("D: golden pastry") == [Component(DEFINING, "golden pastry")]


def test_a_record_without_a_usable_canon_says_which_and_why(record):
    with pytest.raises(CanonError, match="record 041 has no component canon"):
        canon_for({**record, "components": "  "})

    with pytest.raises(CanonError, match="record 041: .*not what isn't"):
        canon_for({**record, "components": "D: a tart with no slice"})


def test_the_records_file_carries_a_reviewed_canon_for_every_record():
    records = rows(records_file())

    assert list(records[0])[-1] == "components"
    # reviewed and applied 2026-12-22: every record carries the canon the director approved
    assert {r["id"] for r in records if r["components"]} == {r["id"] for r in records}
    for record in records:
        assert {c.tier for c in canon_for(record)} <= {DEFINING, GARNISH}


# --- what the canon feeds: the prompt and the brief ----------------------------------------


def test_the_prompt_is_the_style_then_the_canon_then_the_scene(record):
    gloss = "; ".join(c.look for c in canon_for(record))

    prompt = dish_prompt_for(record)

    # the shape tune v4 rendered (scripts/tune_style_v4.py, variant_prompt)
    assert prompt == (
        f"{settings.STYLE_PREFIX}. The dish, component by component: {gloss}. {settings.SCENE_SUFFIX}"
    )


@pytest.mark.parametrize("record_id", sorted(APPROVED))
def test_every_approved_canon_names_the_dish_in_its_first_part(record_id):
    record = next(r for r in rows(records_file()) if r["id"] == record_id)

    # a prompt that never says what the dish is draws anything
    first = canon_for(record)[0]
    assert first.tier == DEFINING and record["recipe"].split()[0] in first.look.lower()


def test_the_briefs_checklist_is_the_same_list_split_by_tier(record):
    components = canon_for(record)

    checklist = tiers(record)

    assert checklist == {
        DEFINING: [c.look for c in components if c.tier == DEFINING],
        GARNISH: [c.look for c in components if c.tier == GARNISH],
    }
    assert len(checklist[DEFINING]) == 2 and len(checklist[GARNISH]) == 2


# --- the review file: one block per record, one line per component -------------------------


def test_the_review_file_goes_back_to_the_column(record):
    text = (
        "# Component canon: review file\n"
        "> Edit the D: and G: lines; everything else is context.\n\n"
        + "\n".join(review_block(record, component_lines(canon_for(record)), note="approved in tune v4"))
        + "\n\n## 001 · carbonara (lazio, primo)\n"
        "> key ingredients: guanciale; egg yolk\n"
        "D: a twirled mound of spaghetti\n"
        "G: crisp guanciale crown\n"
    )

    assert read_review(text) == {
        "041": format_components(canon_for(record)),
        "001": "D: a twirled mound of spaghetti; G: crisp guanciale crown",
    }


def test_the_directors_edits_are_what_comes_back(record):
    block = "\n".join(review_block(record, component_lines(canon_for(record))))

    # the director demotes the pine nuts to a garnish and drops the slice
    edited = block.replace("D: slim ivory pine nuts", "G: slim ivory pine nuts")
    edited = "\n".join(line for line in edited.splitlines() if "a slice cut from the tart" not in line)

    components = parse_components(read_review(edited)["041"])

    assert [c.tier for c in components] == [DEFINING, GARNISH, GARNISH]
    assert all("slice" not in c.look for c in components)


# --- writing the column back into the records file -----------------------------------------


def test_a_csv_line_splits_into_its_raw_fields():
    line = '001,carbonara,"guanciale; egg yolk, whole","a ""quoted"" plating",hot,"Mai la panna!"'

    fields = raw_fields(line)

    assert fields == [
        "001",
        "carbonara",
        '"guanciale; egg yolk, whole"',
        '"a ""quoted"" plating"',
        "hot",
        '"Mai la panna!"',
    ]
    assert ",".join(fields) == line  # nothing is lost on the way


def test_apply_writes_only_the_given_records_and_leaves_the_rest_as_it_was(tmp_path):
    before = records_file()
    target = tmp_path / "recipes.csv"
    target.write_text(before, newline="")
    carbonara = [Component(DEFINING, "a twirled mound of spaghetti"), Component(GARNISH, "crisp guanciale")]

    written = apply_to_csv(target, {"001": carbonara})

    assert written == 1
    after = open(target, newline="").read()
    old_lines, new_lines = before.split("\n"), after.split("\n")
    assert len(old_lines) == len(new_lines) == 102  # 101 lines and the trailing newline
    assert [i for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b] == [1]  # only 001
    record = rows(after)[0]
    assert record["id"] == "001" and record["recipe"] == "carbonara"
    assert record["components"] == "D: a twirled mound of spaghetti; G: crisp guanciale"
    assert record["key_ingredients"].startswith("guanciale; egg yolk")  # its other columns as they were


def test_apply_refuses_a_file_without_the_column(tmp_path):
    target = tmp_path / "old.csv"
    target.write_text("id,recipe\n001,carbonara\n")

    with pytest.raises(CanonError, match="no components column"):
        apply_to_csv(target, {"001": [Component(DEFINING, "a mound of spaghetti")]})
