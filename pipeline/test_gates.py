"""The gates on the Card, tested offline: no agent, no LLM, no GPU (the 2.4 pattern).

    .venv/bin/python -m pipeline.test_gates
"""

from pipeline.judge import Review
from pipeline.planner import PlannerPlan
from pipeline.recipe_card import Card, gate_speech


def test_gates() -> None:
    card = Card(record={"recipe": "torta della nonna"}, run_id="test")

    # no plan yet: speech is refused
    refusal = gate_speech(card)
    assert refusal and "plan_recipe" in refusal, "no plan yet"

    # with a plan but no dish, still refused
    card.plan = PlannerPlan(
        dish_prompt="a tart", motion_prompt="steam rises", negative_prompt=""
    )
    refusal = gate_speech(card)
    assert refusal and "no dish got PASS" in refusal, "no dish yet"

    # a dish with no review: still refused
    card.dishes.append(("media/dish-1.png", "a custard tart"))
    assert gate_speech(card), "unreviewed dish"

    # a RETRY dish: still refused
    card.reviews["media/dish-1.png"] = Review(
        verdict="RETRY", problems=["no pine nuts visible"], fix="add pine nuts on top"
    )
    assert gate_speech(card), "RETRY dish"

    # a PASS dish: allowed
    card.dishes.append(("media/dish-2.png", "a custard tart with pine nuts"))
    card.reviews["media/dish-2.png"] = Review(verdict="PASS", problems=[], fix="")
    assert gate_speech(card) is None, "PASS dish lets the voice through"

    print("gate tests: all OK")


if __name__ == "__main__":
    test_gates()
