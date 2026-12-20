"""The dish-fidelity judge: a separate VLM that checks the dish against the brief.

Adapted from the course lesson 2.4 (02-multi-agent-media-workflows, MIT). The
judge has its own instructions and one job: compare a dish image with the
brief built from the recipe record. It is pinned to one model with no
fallback — a fallback would switch judges on a busy minute, and you'd get
verdicts from a model you didn't test.
"""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, model_validator
from pydantic_ai import Agent, BinaryContent

from pipeline import settings
from pipeline.agent_utils import token_factory_model


class Review(BaseModel):
    verdict: Literal["PASS", "RETRY"]
    problems: list[str]
    fix: str
    garnish_notes: list[str] = []  # tiered brief: garnish gaps on a PASS, never a RETRY

    @model_validator(mode="after")
    def retry_says_what_to_change(self):
        if self.verdict == "RETRY" and not (self.problems and self.fix.strip()):
            raise ValueError("A RETRY needs at least one problem and a fix for the prompt.")
        return self


def dish_brief(record: dict, tiers: dict | None = None) -> str:
    """The judge's brief, built from one CSV row. Sentences stay positive.

    tiers (optional): {"defining": [...], "garnish": [...]} — the record's
    component canon. With tiers the brief judges on two levels: a missing or
    wrong DEFINING component is a RETRY, a missing GARNISH is a PASS with a
    garnish note. Without tiers the record's ingredients are judged as one
    list. Hot/cold and steam were dropped from the visual contract on
    2026-12-20 (director's decision: steam rendering is unreliable) — the
    record's `hot` column stays data, it no longer drives the judge.
    """
    must_not = (
        "readable text or letters, logos or brand names, loose ingredients "
        "scattered on the table outside the dish (everything edible is served in the dish)"
    )
    if tiers:
        return f"""
Idea: the finished dish "{record['recipe']}" (a {record['course']} from {record['region']}),
illustrated for a recipe card series

Defining components — RETRY if any is missing or plainly wrong:
{"; ".join(tiers["defining"])}

Garnish components — their absence or faintness is a PASS with a garnish note, never a RETRY:
{"; ".join(tiers["garnish"])}

Plating: {record['plating']}
Must not show: {must_not}
""".strip()
    return f"""
Idea: the finished dish "{record['recipe']}" (a {record['course']} from {record['region']}),
illustrated for a recipe card series

Must show: {record['recipe']} as the main subject, made with {record['key_ingredients']},
plated as follows: {record['plating']}
Must not show: {must_not}
""".strip()


def image_judge_for(record: dict, tiers: dict | None = None) -> Agent:
    """The judge agent for one record: its brief in the instructions, one pinned model."""
    rules = (
        """PASS only if every DEFINING component is clearly present and correct and
    nothing from "Must not show" is in the image. A missing or faint GARNISH
    component is NOT a RETRY: PASS and record it in garnish_notes. Otherwise
    RETRY: list the problems and say how to change the image prompt to fix them."""
        if tiers
        else """PASS only if everything in "Must show" is clearly visible and nothing
    from "Must not show" is in the image. Otherwise RETRY: list the problems
    and say how to change the image prompt to fix them."""
    )
    instructions = f"""
    You review dish illustrations for an Italian recipe card series. Compare the image
    with the brief:

    {dish_brief(record, tiers)}

    {rules}
    """.strip()
    return Agent(
        model=token_factory_model(settings.JUDGE_MODEL),
        name="dish_judge",
        output_type=Review,
        instructions=instructions,
    )


def image_content(path: Path) -> BinaryContent:
    return BinaryContent(data=path.read_bytes(), media_type=f"image/{path.suffix[1:]}")


async def judge(agent: Agent, image: Path, **kwargs):
    """One judge call on one image. Returns the run: .output is the Review."""
    return await agent.run(["Review this image.", image_content(image)], **kwargs)
