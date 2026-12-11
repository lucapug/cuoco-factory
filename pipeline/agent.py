"""The media agent: one run, one recipe.

The Module 2 pattern (course lessons 2.2-2.4, MIT): the agent has the GPU
tools, the judge runs as a separate agent (agent delegation through a tool),
the Card carries the per-run state, and the gates live in plain code so the
agent can't skip them. The planner is a sub-agent called once per card.
A dish is made as options (lesson 2.3): one batch is the same prompt at
several seeds, and the judge's first PASS is the dish.
"""

from pathlib import Path

from pydantic_ai import Agent, RunContext

from pipeline.agent_utils import NamedCallback, lesson_model
from pipeline.gpu_tools import (
    generate_dish,
    generate_voice,
    start_dish_endpoint,
    stop_dish_endpoint,
)
from pipeline.judge import image_judge_for, judge
from pipeline.planner import make_planner
from pipeline.recipe_card import Card


async def plan_recipe(ctx: RunContext[Card]) -> dict:
    """
    Write the dish and motion prompts for the record, and the English caption
    of its voice line. Called once per card.
    Returns {dish_prompt, motion_prompt, negative_prompt, caption_en}.
    """
    card = ctx.deps
    if card.plan is not None:  # one plan per card: asking again returns the saved one
        return card.plan.model_dump()
    planner = make_planner()
    record_text = (
        f"recipe: {card.record['recipe']}\n"
        f"region: {card.record['region']}\n"
        f"course: {card.record['course']}\n"
        f"key ingredients: {card.record['key_ingredients']}\n"
        f"plating: {card.record['plating']}\n"
        f"served: {'hot' if card.record['hot'] == 'hot' else 'cold'}\n"
        f"voice line (not yours to change): {card.record['voice_line']}"
    )
    card.plan = (await planner.run(record_text)).output
    # Safety: the planner's negative_prompt must not contain an ingredient the
    # dish itself has — that would push the model away from the dish. Strip it
    # by full ingredient phrase: a first-word match would kill neighbours too
    # ("pine nuts" would strip "pine branches").
    for ingredient in card.record["key_ingredients"].split(";"):
        phrase = ingredient.strip().lower()
        if phrase and phrase in card.plan.negative_prompt.lower():
            card.plan.negative_prompt = ", ".join(
                part
                for part in (s.strip() for s in card.plan.negative_prompt.split(","))
                if phrase not in part.lower()
            )
            print(f"stripped '{phrase}' from the recipe negatives: the dish contains it")
    return card.plan.model_dump()


async def review_dish(ctx: RunContext[Card], image: str | None = None) -> dict | str:
    """
    Check dish images against the brief before the voice line is made.
    With no image: review the dishes that have no review yet, in the order
    generate_dish made them, and stop at the first PASS — the options after it
    stay unreviewed. With an image (one of the paths generate_dish returned):
    review that one.
    Returns {passed, reviews}: the first path that got PASS (None if none did)
    and, for each image reviewed here, its path, seed, verdict, problems and fix.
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
            run = await judge(image_judge_for(card.record), Path(path), usage=ctx.usage)
            card.reviews[path] = run.output
        review = card.reviews[path]
        reviews.append({"path": path, "seed": card.seed_of(path), **review.model_dump()})
        if review.verdict == "PASS":
            break  # the first PASS is the dish
    return {"passed": card.passed_dish(), "reviews": reviews}


MEDIA_INSTRUCTIONS = """
You make the media assets for one recipe record. The tools know the record:
you never need to look up its fields.

1. Call plan_recipe once: it writes the prompts and the English caption, and saves them.
2. Start the dish endpoint (start_dish_endpoint) and generate the dish with
   generate_dish and the plan's dish_prompt. One call renders one batch: the
   same prompt at several seeds. It returns the paths of the options.
3. Check the batch with review_dish() — no argument. The judge reviews the
   options in order and stops at the first PASS. KEEP THE ENDPOINT RUNNING
   while you review: a retry batch on a warm endpoint costs seconds, a cold
   start costs minutes.
4. If "passed" is None, call generate_dish once more with the prompt changed
   by the reviews' fixes, and check the new batch with review_dish(). At most
   three dish batches in total.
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
