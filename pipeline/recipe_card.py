"""The Card: one run's ledger, passed to every tool as `ctx.deps`.

Adapted from the course lesson 2.4 (02-multi-agent-media-workflows, MIT): the
Card stores the recipe record, the planner's prompts, every dish option the
run made, its saved judge reviews, and the voice line. It lives in memory: a
new Card resets it. The gates are plain code, so they can be tested without
the agent or any LLM call (tests/unit/test_gates.py, tests/unit/test_dish_options.py).
"""

from dataclasses import dataclass, field
from pathlib import Path

from pipeline import settings
from pipeline.captions import srt, wav_seconds
from pipeline.canon import dish_prompt_for
from pipeline.judge import Judgement
from pipeline.planner import PlannerPlan


@dataclass
class Dish:
    """One rendered option of a dish batch."""
    path: str
    prompt: str
    seed: int
    batch: int  # the dish batch of the run that rendered it, from 1
    sha256: str | None = None  # the file's fingerprint, taken as soon as it is rendered
    gen_s: float | None = None  # how long the render took


@dataclass
class Card:
    record: dict  # one row of data/recipes_100.csv
    run_id: str
    # where this run's assets land, locally. Given, never assumed: a default
    # would write relative to whatever folder the process runs in
    media_dir: Path
    max_dish_batches: int = settings.MAX_DISH_BATCHES  # before the record gives up
    plan: PlannerPlan | None = None
    dishes: list[Dish] = field(default_factory=list)  # every rendered option, in order
    reviews: dict[str, Judgement] = field(default_factory=dict)  # path -> saved judgement
    voice: str | None = None  # the voice line, once generate_voice made it

    @property
    def dish_prompt(self) -> str:
        """The prompt of every option of this record: the series style over the
        record's component canon (pipeline/canon.py). The same for every batch —
        a retry is the same prompt at new seeds. The canon is the contract: the
        judge's fixes explain what it saw and go in the trace, they never
        rewrite the prompt."""
        return dish_prompt_for(self.record)

    @property
    def dish_batches(self) -> int:
        """Dish batches made so far."""
        return self.dishes[-1].batch if self.dishes else 0

    def next_seeds(self, count: int) -> list[int]:
        """The seeds of the next dish batch: DISH_SEED plus the option's index
        in the run, so a retry batch samples new seeds instead of repeating
        the ones the last batch already tried.
        """
        first = len(self.dishes)
        return [settings.DISH_SEED + first + i for i in range(count)]

    def seed_of(self, path: str) -> int | None:
        """The seed a dish option was rendered with."""
        return next((dish.seed for dish in self.dishes if dish.path == path), None)

    def passed_dish(self) -> str | None:
        """The first dish that got PASS, or None."""
        for dish in self.dishes:
            judgement = self.reviews.get(dish.path)
            if judgement is not None and judgement.review.verdict == "PASS":
                return dish.path
        return None

    def captions(self) -> dict | None:
        """The captions of the spoken line, or None before the plan is written.

        The line in Italian (the record's own voice line, verbatim) and in
        English (the planner's translation). English is the default. Their
        timing exists once the voice was made: one cue, as long as the WAV.
        """
        if self.plan is None:
            return None
        block = {"default": "en", "it": self.record["voice_line"], "en": self.plan.caption_en}
        if self.voice:
            seconds = wav_seconds(self.voice)
            block.update(
                duration_s=seconds,
                srt_it=srt(block["it"], seconds),
                srt_en=srt(block["en"], seconds),
            )
        return block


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
