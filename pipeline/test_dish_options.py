"""The dish options, tested offline: no agent, no LLM, no GPU (the 2.4 pattern).

One batch is the same prompt at several seeds, and the judge's first PASS is
the dish. What makes that true is plain code, so it is checked here with a
fake generator and a fake judge: the seeds a batch gets, when the batches run
out, and that the review stops at the first PASS.

    .venv/bin/python -m pipeline.test_dish_options
"""

import asyncio
import time
from types import SimpleNamespace

from pipeline import agent, gpu_tools, settings
from pipeline.gpu_tools import generate_dish
from pipeline.judge import Review
from pipeline.planner import PlannerPlan
from pipeline.recipe_card import Card, Dish, gate_speech

PROMPT = "a wedge of torta della nonna on a cream plate"
RECORD = {  # what the judge's brief is built from: the fields of a recipes_100.csv row
    "recipe": "torta della nonna",
    "region": "toscana",
    "course": "dolce",
    "key_ingredients": "custard tart; pine nuts; powdered sugar",
    "plating": "wedge slice on a plate; visible custard layer; pine nuts on golden top",
    "hot": "cold",
    "voice_line": "La nonna non sbaglia mai!",
}
PLAN = PlannerPlan(
    dish_prompt=PROMPT,
    motion_prompt="steam rises",
    negative_prompt="pine branches",
    caption_en="Grandma is never wrong!",
)


class FakeContext:
    """What a tool reads from its RunContext: the Card, and a usage to count tokens in."""

    def __init__(self, card: Card):
        self.deps = card
        self.usage = None


class FakeEndpoint:
    """A warm dish endpoint: the generator takes its URL and token from it."""

    url = "http://dish-endpoint"
    token = "fake"


class FakeGenerator:
    """Stands in for ImageGenerator: renders no image, remembers every call."""

    renders = []  # (prompt, seed) of every generate_image_tool call, in order
    last = None  # the last instance made, to read its settings from

    def __init__(self, endpoint, model, **kwargs):
        self.kwargs = kwargs
        FakeGenerator.last = self

    def generate_image_tool(self, prompt, prefix="sana", seed=None):
        FakeGenerator.renders.append((prompt, seed))
        return f"media/{prefix}-{len(FakeGenerator.renders)}.png"


class FakeJudge:
    """Stands in for the judge agent: answers from a script, counts its calls."""

    def __init__(self, *verdicts: str):
        self.verdicts = list(verdicts)
        self.calls = 0

    async def __call__(self, judge_agent, image, **kwargs):
        self.calls += 1
        verdict = self.verdicts.pop(0)
        retry = verdict == "RETRY"  # a RETRY has to say what to change
        return SimpleNamespace(
            output=Review(
                verdict=verdict,
                problems=["no pine nuts visible"] if retry else [],
                fix="add slim pine nuts on the crust" if retry else "",
            )
        )


def warm_fake_endpoint() -> None:
    """Make generate_dish find a running endpoint and a generator that costs nothing."""
    gpu_tools.endpoints["sana"] = FakeEndpoint()
    gpu_tools.running_since["sana"] = time.monotonic()
    gpu_tools.ImageGenerator = FakeGenerator


def card_with_dishes(count: int) -> Card:
    """A card with `count` rendered options of one batch, none reviewed."""
    card = Card(record=RECORD, run_id="test", plan=PLAN)
    for seed in card.next_seeds(count):
        card.dishes.append(
            Dish(path=f"media/dish_seed{seed}.png", prompt=PROMPT, seed=seed, batch=1)
        )
    return card


def test_batches() -> None:
    card = Card(record=RECORD, run_id="test")
    ctx = FakeContext(card)
    warm_fake_endpoint()

    # no plan yet: refused before anything is rendered
    refusal = generate_dish(ctx, PROMPT)
    assert refusal == "Stop: the prompts aren't written yet. Call plan_recipe first."
    card.plan = PLAN

    # one batch: the same prompt at DISH_OPTIONS seeds, DISH_SEED + the option's index
    n = settings.DISH_OPTIONS
    first = generate_dish(ctx, PROMPT)
    assert len(first) == n, first
    seeds = [dish.seed for dish in card.dishes]
    assert seeds == [settings.DISH_SEED + i for i in range(n)], seeds
    assert {dish.batch for dish in card.dishes} == {1} and card.dish_batches == 1
    assert FakeGenerator.renders == [(PROMPT, seed) for seed in seeds]
    # the two negative layers reach the server joined: the series rules + the dish's
    negatives = FakeGenerator.last.kwargs["negative_prompt"]
    assert negatives == f"{settings.DISH_NEGATIVE_PROMPT}, pine branches", negatives

    # a retry batch: new seeds, it never repeats the ones already tried
    generate_dish(ctx, PROMPT + " with slim pine nuts on the crust")
    assert card.dish_batches == 2
    assert [dish.seed for dish in card.dishes[n:]] == [settings.DISH_SEED + n + i for i in range(n)]
    generate_dish(ctx, PROMPT)
    assert card.dish_batches == card.max_dish_batches

    # the fourth batch is refused: nothing is rendered
    renders = len(FakeGenerator.renders)
    refusal = generate_dish(ctx, PROMPT)
    assert refusal.startswith("Stop: no dish batches left"), refusal
    assert len(FakeGenerator.renders) == renders


def test_review() -> None:
    card = card_with_dishes(4)
    ctx = FakeContext(card)
    paths = [dish.path for dish in card.dishes]

    # the judge stops at the first PASS: the options after it are never sent
    fake = agent.judge = FakeJudge("RETRY", "RETRY", "PASS", "PASS")
    result = asyncio.run(agent.review_dish(ctx))
    assert fake.calls == 3, fake.calls
    assert result["passed"] == paths[2]
    assert [review["verdict"] for review in result["reviews"]] == ["RETRY", "RETRY", "PASS"]
    assert [review["seed"] for review in result["reviews"]] == [7, 8, 9]
    assert paths[3] not in card.reviews
    assert gate_speech(card) is None  # the PASS opens the gate to the voice

    # asked again with no argument: a dish already got PASS, the judge isn't asked
    again = asyncio.run(agent.review_dish(ctx))
    assert fake.calls == 3 and again["reviews"] == [] and again["passed"] == paths[2]

    # one option on request: reviewed once, the second ask returns the saved review
    one = asyncio.run(agent.review_dish(ctx, paths[3]))
    assert fake.calls == 4 and one["reviews"][0]["verdict"] == "PASS"
    assert one["passed"] == paths[2]  # the first PASS stays the dish
    asyncio.run(agent.review_dish(ctx, paths[3]))
    assert fake.calls == 4

    # a path generate_dish never returned: refused, no judge call
    fake = agent.judge = FakeJudge()
    refusal = asyncio.run(agent.review_dish(ctx, "media/somewhere-else.png"))
    assert refusal == "Stop: pass one of the paths generate_dish returned."
    assert fake.calls == 0

    # no PASS in a batch: every option is reviewed, and the voice stays gated
    card = card_with_dishes(3)
    fake = agent.judge = FakeJudge("RETRY", "RETRY", "RETRY")
    result = asyncio.run(agent.review_dish(FakeContext(card)))
    assert fake.calls == 3 and result["passed"] is None
    assert len(card.reviews) == 3 and gate_speech(card)


if __name__ == "__main__":
    test_batches()
    test_review()
    print("dish option tests: all OK")
