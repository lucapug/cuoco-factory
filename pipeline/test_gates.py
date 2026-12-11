"""The gates on the Card, tested offline: no agent, no LLM, no GPU (the 2.4 pattern).

The voice waits for a dish PASS, and speaks the record's own line.

    .venv/bin/python -m pipeline.test_gates
"""

from types import SimpleNamespace

from pipeline import gpu_tools
from pipeline.judge import Review
from pipeline.planner import PlannerPlan
from pipeline.recipe_card import Card, Dish, gate_speech


def test_gates() -> None:
    card = Card(record={"recipe": "torta della nonna"}, run_id="test")

    # no plan yet: speech is refused
    refusal = gate_speech(card)
    assert refusal and "plan_recipe" in refusal, "no plan yet"

    # with a plan but no dish, still refused
    card.plan = PlannerPlan(
        dish_prompt="a tart",
        motion_prompt="steam rises",
        negative_prompt="",
        caption_en="Grandma is never wrong!",
    )
    refusal = gate_speech(card)
    assert refusal and "no dish got PASS" in refusal, "no dish yet"

    # a dish with no review: still refused
    card.dishes.append(Dish(path="media/dish-1.png", prompt="a custard tart", seed=7, batch=1))
    assert gate_speech(card), "unreviewed dish"

    # a RETRY dish: still refused
    card.reviews["media/dish-1.png"] = Review(
        verdict="RETRY", problems=["no pine nuts visible"], fix="add pine nuts on top"
    )
    assert gate_speech(card), "RETRY dish"

    # a PASS dish: allowed
    card.dishes.append(
        Dish(path="media/dish-2.png", prompt="a custard tart with pine nuts", seed=8, batch=1)
    )
    card.reviews["media/dish-2.png"] = Review(verdict="PASS", problems=[], fix="")
    assert gate_speech(card) is None, "PASS dish lets the voice through"


def test_voice_line() -> None:
    """The gate on the voice tool itself, and what it speaks: the record's own line."""
    record = {"recipe": "torta della nonna", "voice_line": "La nonna non sbaglia mai!"}
    card = Card(
        record=record,
        run_id="test",
        plan=PlannerPlan(
            dish_prompt="a tart",
            motion_prompt="steam rises",
            negative_prompt="",
            caption_en="Grandma is never wrong!",
        ),
    )
    ctx = SimpleNamespace(deps=card)
    spoken = []

    def fake_voice_job(text, run_id, media_dir):
        spoken.append(text)
        return "media/voice.wav"

    gpu_tools.run_voice_job = fake_voice_job

    # no PASS yet: the tool refuses, and no Job is started
    assert gpu_tools.generate_voice(ctx).startswith("Stop:")
    assert spoken == [] and card.voice is None

    card.dishes.append(Dish(path="media/dish-3.png", prompt="a custard tart", seed=7, batch=1))
    card.reviews["media/dish-3.png"] = Review(verdict="PASS", problems=[], fix="")
    assert gpu_tools.generate_voice(ctx) == "media/voice.wav"
    # the Italian line, verbatim — never the English caption
    assert spoken == ["La nonna non sbaglia mai!"] and card.voice == "media/voice.wav"


if __name__ == "__main__":
    test_gates()
    test_voice_line()
    print("gate tests: all OK")
