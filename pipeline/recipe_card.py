"""The Card: one run's ledger, passed to every tool as `ctx.deps`.

Adapted from the course lesson 2.4 (02-multi-agent-media-workflows, MIT): the
Card stores the recipe record, the planner's prompts, every dish the run made,
its saved judge reviews, and the voice line. It lives in memory: a new Card()
resets it. The gates are plain code, so they can be tested without the agent
or any LLM call (test_gates.py).
"""

from dataclasses import dataclass, field
from pathlib import Path

from pipeline.judge import Review
from pipeline.planner import PlannerPlan


@dataclass
class Card:
    record: dict  # one row of data/recipes_100.csv
    run_id: str
    max_dish_batches: int = 3  # new dish batches per run (course: max_image_attempts=3)
    media_dir: Path = Path("out")  # where this run's assets land, locally
    plan: PlannerPlan | None = None
    dishes: list[tuple[str, str]] = field(default_factory=list)  # (path, prompt)
    reviews: dict[str, Review] = field(default_factory=dict)  # path -> saved Review
    voice: str | None = None  # the voice line, once generate_voice made it

    def passed_dish(self) -> str | None:
        """The first dish that got PASS, or None."""
        for path, _ in self.dishes:
            review = self.reviews.get(path)
            if review is not None and review.verdict == "PASS":
                return path
        return None


def gate_speech(card: Card) -> str | None:
    """Why the voice line can't be made yet, or None if it can.

    The proposal gates speech on the dish: no accepted dish, no voice.
    """
    if card.plan is None:
        return "Stop: the prompts aren't written yet. Call plan_recipe first."
    if card.passed_dish() is None:
        return (
            "Stop: no dish got PASS yet. Check a dish with review_dish, or make "
            "another batch with the reviews' fix."
        )
    return None
