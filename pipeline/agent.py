"""The media agent: one run, one recipe.

The Module 2 pattern (course lessons 2.2-2.4, MIT): the agent has the GPU
tools, the judge runs as a separate agent (agent delegation through a tool),
the Card carries the per-run state, and the gates live in plain code so the
agent can't skip them. The planner is a sub-agent called once per card.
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
    Write the dish and motion prompts for the record. Called once per card.
    Returns {dish_prompt, motion_prompt}.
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


async def review_dish(ctx: RunContext[Card], image: str) -> dict:
    """
    Check a dish image against the brief before the voice line is made.
    Pass one of the paths generate_dish returned.
    Returns PASS, or RETRY with the problems and a fix for the prompt.
    """
    card = ctx.deps
    if image not in [path for path, _ in card.dishes]:
        return "Stop: pass one of the paths generate_dish returned."
    if image not in card.reviews:  # one review per image: no second vote
        run = await judge(image_judge_for(card.record), Path(image), usage=ctx.usage)
        card.reviews[image] = run.output
    return card.reviews[image].model_dump()


MEDIA_INSTRUCTIONS = """
You make the media assets for one recipe record, from the record in deps.

1. Call plan_recipe once: it writes the dish and motion prompts and saves them.
2. Start the dish endpoint (start_dish_endpoint) and generate the dish with
   generate_dish and the plan's dish_prompt.
3. Check the dish with review_dish. KEEP THE ENDPOINT RUNNING while you review:
   a retry batch on a warm endpoint costs seconds, a cold start costs minutes.
4. If the review says RETRY, generate once more with the prompt changed by the
   review's fix, and check the new dish. At most three dish batches in total.
5. When a dish gets PASS — or when no batch is left — call stop_dish_endpoint.
6. If a dish got PASS, call generate_voice with the record's voice line
   (the `voice_line` field of the record, verbatim — never rewrite it).
   Never add negations like "no text" to a dish prompt: the factory's
   negative_prompt already handles them.
7. Answer with: the dish path that got PASS, what the judge said, and the
   voice path. If no dish got PASS, say why there is no voice.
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
