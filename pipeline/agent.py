"""The media agent: one run, one recipe.

The Module 2 pattern (course lessons 2.2-2.4, MIT): the agent has the GPU
tools, the judge runs as a separate agent (agent delegation through a tool),
the Card carries the per-run state, and the gates live in plain code so the
agent can't skip them. The planner is a sub-agent called once per card.
A dish is made as options (lesson 2.3): one batch is the same prompt at
several seeds, and the judge's first PASS is the dish.
"""

import time
from pathlib import Path

from pydantic_ai import Agent, RunContext

from pipeline import settings
from pipeline.agent_utils import NamedCallback, lesson_model
from pipeline.canon import tiers
from pipeline.gpu_tools import (
    generate_dish,
    generate_voice,
    start_dish_endpoint,
    stop_dish_endpoint,
)
from pipeline.judge import Judgement, image_judge_for, judge, ride_out_overloads
from pipeline.media import file_sha256
from pipeline.planner import make_planner, record_text, without_own_ingredients
from pipeline.recipe_card import Card


async def plan_recipe(ctx: RunContext[Card]) -> dict:
    """
    Write the recipe negatives, the motion prompt and the English caption of
    the voice line for the record. Called once per card.
    Returns {motion_prompt, negative_prompt, caption_en}. The dish prompt is
    not among them: it is the record's component canon (Card.dish_prompt).
    """
    card = ctx.deps
    if card.plan is not None:  # one plan per card: asking again returns the saved one
        return card.plan.model_dump()
    planner = make_planner()
    card.plan = (await planner.run(record_text(card.record))).output
    # The negatives must never push the model away from the dish's own ingredients
    card.plan.negative_prompt = without_own_ingredients(card.record, card.plan.negative_prompt)
    return card.plan.model_dump()


async def review_dish(ctx: RunContext[Card], image: str | None = None) -> dict | str:
    """
    Check dish images against the brief before the voice line is made.
    With no image: review the dishes that have no review yet, in the order
    generate_dish made them, and stop at the first PASS — the options after it
    stay unreviewed. With an image (one of the paths generate_dish returned):
    review that one.
    Returns {passed, reviews}: the first path that got PASS (None if none did)
    and, for each image reviewed here, its path, seed, verdict, problems, fix
    and garnish notes.
    """
    card = ctx.deps
    paths = [dish.path for dish in card.dishes]
    if image is not None and image not in paths:
        return "Stop: pass one of the paths generate_dish returned."
    if image is None:
        # A dish already got PASS: nothing is left to decide, so the judge isn't asked
        todo = [] if card.passed_dish() else [path for path in paths if path not in card.reviews]
    else:
        todo = [image]

    reviews = []
    for path in todo:
        if path not in card.reviews:  # one review per image: no second vote
            # The brief is the record's canon on two levels: defining RETRY, garnish PASS with a note
            judge_for = image_judge_for(card.record, tiers(card.record))
            call = await ride_out_overloads(lambda: judge(judge_for, Path(path), usage=ctx.usage))
            card.reviews[path] = Judgement(call.run.output, judge_ms=round(call.ms))
        review = card.reviews[path].review
        reviews.append({"path": path, "seed": card.seed_of(path), **review.model_dump()})
        if review.verdict == "PASS":
            break  # the first PASS is the dish
    return {"passed": card.passed_dish(), "reviews": reviews}


MEDIA_INSTRUCTIONS = """
You make the media assets for one recipe record. The tools know the record:
you never need to look up its fields.

1. Call plan_recipe once: it writes the recipe negatives, the motion prompt and
   the English caption, and saves them. The dish prompt is the record's own
   component canon: no tool asks you for it.
2. Start the dish endpoint (start_dish_endpoint) and generate the dish with
   generate_dish() — no argument. One call renders one batch: the same prompt
   at several seeds. It returns the paths of the options.
3. Check the batch with review_dish() — no argument. The judge reviews the
   options in order and stops at the first PASS. KEEP THE ENDPOINT RUNNING
   while you review: a retry batch on a warm endpoint costs seconds, a cold
   start costs minutes.
4. If "passed" is None, call generate_dish() once more and check the new batch
   with review_dish(). A retry is the same prompt at new seeds: the reviews'
   fixes say what the judge saw and are kept in the trace, they don't change
   the prompt. At most three dish batches in total.
5. When a dish got PASS — or when no batch is left — call stop_dish_endpoint.
6. If a dish got PASS, call generate_voice() — no argument. It speaks the
   record's own line, in Italian. Never add negations like "no text" to a dish
   prompt: the factory's negative_prompt already handles them.
7. Answer with: the dish path that got PASS and its seed, what the judge said,
   and the voice path. If no dish got PASS, say why there is no voice.
""".strip()

media_agent = Agent(
    name="media_agent",
    model=lesson_model(),
    deps_type=Card,
    tools=[
        plan_recipe,
        start_dish_endpoint,
        generate_dish,
        stop_dish_endpoint,
        review_dish,
        generate_voice,
    ],
    instructions=MEDIA_INSTRUCTIONS,
)
