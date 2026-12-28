"""The dish-fidelity judge: a separate VLM that checks the dish against the brief.

Adapted from the course lesson 2.4 (02-multi-agent-media-workflows, MIT). The
judge has its own instructions and one job: compare a dish image with the
brief built from the recipe record. It is pinned to one model with no
fallback — a fallback would switch judges on a busy minute, and you'd get
verdicts from a model you didn't test.

Rubric v2 (director's decision of 2026-12-27, after the golden set of 30: judge–human
agreement 66.7% GLM / 76.7% Nemotron, and most of the gap on this rule): "scattered
outside the dish" means a visible spill or heap on the table — a light dusting
around the dish and the blurred background are not violations — and defining
components must be integrated as the brief says, not just present.

Two levels (director's decision of 2026-12-20): with a record's canon tiers
the brief splits the dish into DEFINING and GARNISH components. A missing or
wrong defining component is a RETRY; a missing garnish is a PASS with a note
(`garnish_notes`): the quality is recorded in the trace, never paid for with
a retry.

The judge is the neck of the pipeline (tune v4: about 2 s to render an option,
15-25 s to judge it), so it is called through two helpers. `ride_out_overloads`
waits out the Token Factory's 529 windows instead of losing the verdict, and
`VerdictStore` never buys the same verdict twice.
"""

import asyncio
import hashlib
import json
import random
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, model_validator
from pydantic_ai import Agent, BinaryContent

from pipeline import settings
from pipeline.agent_utils import token_factory_model

RETRY_ATTEMPTS = 6  # 30 s x attempt, jittered: about 10 minutes of ride-through at most
RETRY_BACKOFF_S = 30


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


@dataclass
class Judgement:
    """What the judge said about one option, and what it took to hear it."""

    review: Review
    judge_ms: float | None = None  # wall time of the call, 529 waits included
    cached: bool = False  # came from the verdict store: no call, no cost
    tokens: tuple[int, int] = (0, 0)  # input and output tokens of the call
    overloads: int = 0  # 529s met and ridden out on the way
    waited_s: float = 0.0  # spent waiting those out


def dish_brief(record: dict, tiers: dict | None = None) -> str:
    """The judge's brief, built from one CSV row. Sentences stay positive.

    tiers (optional): {"defining": [...], "garnish": [...]} — the record's
    component canon (pipeline/canon.py). With tiers the brief judges on two
    levels: a missing or wrong DEFINING component is a RETRY, a missing GARNISH
    is a PASS with a garnish note. The canon is then the whole visual contract:
    the record's `plating` column predates it and would contradict it (041
    asked for a "wedge slice on a plate" next to a whole-tart allowance). Hot
    and cold were dropped from the visual contract on 2026-12-20 (director's
    decision: steam rendering is unreliable) — the record's `hot` column stays
    data, it no longer drives the judge.
    """
    must_not = (
        "readable text or letters, logos or brand names; loose ingredients "
        "spilled OUTSIDE the dish on the table, board or cloth — a visible spill "
        "or heap (flour, icing sugar, chili flakes), even an ingredient the dish "
        "itself uses: everything edible is served in the dish. A light dusting on "
        "the plate rim or on the table right around the dish is NOT a violation, "
        "and neither is anything in the blurred background (props on the counter "
        "are scenery, not the dish); fresh herb sprigs or leaves on the dish that "
        "no component in this brief mentions (herbs are allowed only where the "
        "brief names them)"
    )
    idea = (
        f"Idea: the finished dish \"{record['recipe']}\" "
        f"(a {record['course']} from {record['region']}), illustrated for a recipe card series"
    )
    if tiers:
        lines = [
            idea,
            "",
            "Defining components — RETRY if any is missing or plainly wrong:",
            "; ".join(tiers["defining"]),
        ]
        if tiers["garnish"]:
            lines += [
                "",
                "Garnish components — their absence or faintness is a PASS with a garnish "
                "note, never a RETRY. Garnish sits on the dish; a spill or heap "
                "around or beside it is a Must-not-show violation, not a garnish "
                "note (a light dusting is neither):",
                "; ".join(tiers["garnish"]),
            ]
        lines += ["", f"Must not show: {must_not}"]
        return "\n".join(lines)
    return f"""
{idea}

Must show: {record['recipe']} as the main subject, made with {record['key_ingredients']},
plated as follows: {record['plating']}
Must not show: {must_not}
""".strip()


def image_judge_for(record: dict, tiers: dict | None = None, model: str | None = None) -> Agent:
    """The judge agent for one record: its brief in the instructions, one pinned model.
    `model` (scripts/golden_set.py) judges the same brief with another candidate."""
    rules = (
        """PASS only if every DEFINING component is clearly present and correct and
integrated as the brief describes (tossed through, nestled among, resting on),
not merely present somewhere in the dish, and nothing from "Must not show" is in
the image. A missing or faint GARNISH component is NOT a RETRY: PASS and record
it in garnish_notes. Otherwise RETRY: list the problems and say how to change
the image prompt to fix them."""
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
        model=token_factory_model(model or settings.JUDGE_MODEL),
        name="dish_judge",
        output_type=Review,
        instructions=instructions,
    )


def image_content(path: Path) -> BinaryContent:
    return BinaryContent(data=path.read_bytes(), media_type=f"image/{path.suffix[1:]}")


async def judge(agent: Agent, image: Path, **kwargs):
    """One judge call on one image. Returns the run: .output is the Review."""
    return await agent.run(["Review this image.", image_content(image)], **kwargs)


@dataclass
class Call:
    """A judge call as it happened: its run, how long it took end to end, and
    how many 529s it rode out on the way."""

    run: object
    ms: float
    overloads: int = 0
    waited_s: float = 0.0


def _say_overloaded(attempt: int, delay: float) -> None:
    print(f"judge overloaded (529), retry {attempt} in {delay:.0f} s", flush=True)


async def ride_out_overloads(call, *, attempts: int = RETRY_ATTEMPTS, backoff_s: float = RETRY_BACKOFF_S,
                             sleep=asyncio.sleep, on_retry=None) -> Call:
    """Run one model call and wait out the Token Factory's overload windows.

    On 2026-12-20 Token Factory answered 529 "System is overloaded" in bursts
    of minutes while answering normally in between. The judge is pinned with no
    fallback, and a call that gives up there loses a verdict that was already
    rendered and paid for. The backoff grows with each attempt and is jittered,
    so calls running in parallel don't all come back at once. Each wait is said
    out loud — a judge phase that looks still is usually riding one out — or
    reported to `on_retry(attempt, delay)`. Raises the last error once every
    attempt is spent.
    """
    from pydantic_ai.exceptions import ModelOverloadedError

    started, waited = time.monotonic(), 0.0
    for attempt in range(1, attempts + 1):
        try:
            run = await call()
        except ModelOverloadedError:
            if attempt == attempts:
                raise
            delay = backoff_s * attempt * random.uniform(0.5, 1.5)
            waited += delay
            (on_retry or _say_overloaded)(attempt, delay)
            await sleep(delay)
        else:
            return Call(run, (time.monotonic() - started) * 1000, attempt - 1, waited)
    raise AssertionError("unreachable: the loop returns or raises")


class VerdictStore:
    """Verdicts by identity — the image's bytes, its brief and the judge model —
    so the same image is never judged twice.

    A wave that crashes between a verdict and its save finds that verdict here
    on the resume, at no cost and from the same judge (course lesson 3.3: the
    verdict cache per identity hash). One store belongs to one run: the brief's
    wording and the judge's rules are the run's own.
    """

    def __init__(self, path: Path | None = None, on_retry=None):
        self.path = path
        self.on_retry = on_retry  # hears of every 529 the store rides out
        self.verdicts: dict[str, dict] = (
            json.loads(path.read_text()) if path is not None and path.exists() else {}
        )
        self.calls = 0  # judge calls made through this store
        self.hits = 0  # answers served from the store, no call
        self.overloads = 0  # 529s met and ridden out
        self.waited_s = 0.0  # spent waiting those out
        self.tokens = [0, 0]  # input and output tokens of the calls

    @staticmethod
    def identity(data: bytes, brief: str, model: str) -> str:
        return hashlib.sha256(data + brief.encode() + model.encode()).hexdigest()

    def saved(self, identity: str) -> Judgement | None:
        """The verdict already in the store for this identity, if any."""
        entry = self.verdicts.get(identity)
        if entry is None:
            return None
        self.hits += 1
        return Judgement(Review(**entry["review"]), judge_ms=entry["judge_ms"], cached=True)

    async def judge(self, agent: Agent, image: Path, *, brief: str, model: str) -> Judgement:
        """The verdict on this image: from the store if it was judged before,
        otherwise from the judge — then it is in the store."""
        identity = self.identity(image.read_bytes(), brief, model)
        found = self.saved(identity)
        if found is not None:
            return found
        call = await ride_out_overloads(lambda: judge(agent, image), on_retry=self.on_retry)
        usage = call.run.usage
        judgement = Judgement(
            call.run.output, judge_ms=round(call.ms), tokens=(usage.input_tokens, usage.output_tokens),
            overloads=call.overloads, waited_s=call.waited_s,
        )
        self.calls += 1
        self.overloads += call.overloads
        self.waited_s += call.waited_s
        self.tokens[0] += usage.input_tokens
        self.tokens[1] += usage.output_tokens
        self.verdicts[identity] = {
            "review": call.run.output.model_dump(),
            "judge_ms": judgement.judge_ms,
            "at": datetime.now(timezone.utc).isoformat(),
        }
        self.save()
        return judgement

    def save(self) -> None:
        """The store to its file, whole: a reader sees either the old or the new one."""
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.verdicts, indent=1))
        temporary.replace(self.path)
