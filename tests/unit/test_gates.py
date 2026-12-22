"""The gates, in plain code: the voice waits for a dish PASS and speaks the record's own line.

The proposal gates speech on the dish — no accepted dish, no voice — and the
line spoken is the record's, verbatim. Both rules are code, so both are
checked here without the agent or any LLM call (the 2.4 pattern).
"""

from pathlib import Path
from types import SimpleNamespace

from pipeline import gpu_tools
from pipeline.judge import Judgement, Review
from pipeline.recipe_card import Card, Dish, gate_speech


def add_dish(card: Card, seed: int) -> str:
    """One more rendered option on the card, not reviewed yet."""
    path = f"media/dish_seed{seed}.png"
    card.dishes.append(Dish(path=path, prompt="a custard tart", seed=seed, batch=1))
    return path


def review(card: Card, path: str, verdict: str) -> None:
    retry = verdict == "RETRY"  # a RETRY has to say what to change
    card.reviews[path] = Judgement(
        Review(
            verdict=verdict,
            problems=["no pine nuts visible"] if retry else [],
            fix="add pine nuts on top" if retry else "",
        )
    )


# --- the gate on the Card ------------------------------------------------------------------


def test_without_a_plan_the_voice_waits(record, media_dir):
    refusal = gate_speech(Card(record=record, run_id="test", media_dir=media_dir))
    assert refusal and "plan_recipe" in refusal


def test_without_a_passing_dish_the_voice_waits(record, plan, media_dir):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    assert gate_speech(card)  # no dish at all

    unreviewed = add_dish(card, seed=7)
    assert gate_speech(card)  # rendered, never reviewed

    review(card, unreviewed, "RETRY")
    assert gate_speech(card)  # reviewed and refused


def test_a_passing_dish_opens_the_gate(record, plan, media_dir):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    passing = add_dish(card, seed=8)
    review(card, passing, "PASS")
    assert gate_speech(card) is None


# --- the voice tool ------------------------------------------------------------------------


def test_the_voice_tool_starts_no_job_before_a_pass(record, plan, media_dir, voice_jobs):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    add_dish(card, seed=7)

    answer = gpu_tools.generate_voice(SimpleNamespace(deps=card))

    assert answer.startswith("Stop:")
    assert voice_jobs == [] and card.voice is None


def test_the_voice_tool_speaks_the_record_line_verbatim(record, plan, media_dir, voice_jobs):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    passing = add_dish(card, seed=7)
    review(card, passing, "PASS")

    path = gpu_tools.generate_voice(SimpleNamespace(deps=card))

    # the Italian line, exactly as the record carries it — never the English caption
    assert voice_jobs == [record["voice_line"]] == ["La nonna non sbaglia mai!"]
    assert card.voice == path
    assert media_dir in Path(path).parents  # written where the card says, nowhere else
