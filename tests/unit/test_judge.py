"""The judge's plumbing, in plain code: the two-level brief, the ride through
the Token Factory's 529 windows, and the verdict store that never buys the
same verdict twice. No model and no GPU: the judge call is a fake.
"""

import asyncio
import json
from types import SimpleNamespace

import pytest
from PIL import Image
from pydantic_ai.exceptions import ModelOverloadedError
from pydantic_ai.models.function import FunctionModel

from pipeline import judge as judge_module
from pipeline import settings
from pipeline.canon import tiers
from pipeline.judge import (
    Judgement,
    Review,
    VerdictStore,
    dish_brief,
    image_judge_for,
    ride_out_overloads,
)

BRIEF_MODEL = settings.JUDGE_MODEL


# --- the brief ----------------------------------------------------------------------------


def test_with_tiers_the_brief_judges_on_two_levels_and_drops_the_plating(record):
    brief = dish_brief(record, tiers(record))

    assert "Defining components — RETRY if any is missing or plainly wrong:" in brief
    assert "Garnish components — their absence or faintness is a PASS" in brief
    assert "a spill or heap around or beside it is a Must-not-show violation" in brief
    # rubric v2 (2026-12-27, golden set of 30): Sana dusts the table around nearly
    # every dish and the director accepts it — only a visible spill or heap counts
    assert "A light dusting on the plate rim or on the table right around the dish is NOT a violation" in brief
    assert "neither is anything in the blurred background" in brief  # GLM read a tomato on the credenza as a violation
    for look in tiers(record)["defining"]:
        assert look in brief
    # the canon is the whole visual contract: the older `plating` column would
    # contradict it (041: "wedge slice on a plate" next to a whole-tart allowance)
    assert "Plating" not in brief and record["plating"] not in brief
    assert "spilled OUTSIDE the dish on the table, board or cloth" in brief  # the director's rule, narrowed by v2
    assert "even an ingredient the dish itself uses" in brief  # a spill of the dish's own ingredient is still a violation
    assert "herbs are allowed only where the brief names them" in brief  # no invented sprouts (2026-12-22)
    assert "hot" not in brief.lower()


def test_without_tiers_the_brief_is_one_list_with_the_plating(record):
    brief = dish_brief(record)

    assert "Must show:" in brief and record["plating"] in brief
    assert "Defining components" not in brief


def test_a_record_with_no_garnish_has_no_garnish_section():
    brief = dish_brief({"recipe": "x", "course": "primo", "region": "lazio"},
                       {"defining": ["a mound of pasta"], "garnish": []})

    assert "Garnish components" not in brief
    assert "Must not show:" in brief


def test_the_judge_agent_carries_the_tiered_brief_in_its_instructions(record, monkeypatch):
    class Captured(Exception):
        pass

    shown = []

    def model(messages, info):  # shows the agent its first request, then stops
        shown.append(info.instructions)
        raise Captured

    monkeypatch.setattr(judge_module, "token_factory_model", lambda name: FunctionModel(model))
    with pytest.raises(Captured):
        asyncio.run(image_judge_for(record, tiers(record)).run(["Review this image."]))

    (instructions,) = shown  # the agent's system instructions, as the model receives them
    assert "Defining components" in instructions and "Garnish components" in instructions
    assert "A missing or faint GARNISH" in instructions
    assert record["plating"] not in instructions


# --- riding out the overloads -------------------------------------------------------------


def scripted(*answers):
    """A judge call that answers in this order: "529" raises the overload, anything else returns."""
    calls = []

    async def call():
        calls.append(1)
        answer = answers[len(calls) - 1]
        if answer == "529":
            raise ModelOverloadedError("scripted", "System is overloaded")
        return SimpleNamespace(output=a_review(answer))

    return call, calls


def a_review(verdict: str) -> Review:
    """A valid verdict: a RETRY says what to change."""
    refused = verdict == "RETRY"
    return Review(
        verdict=verdict,
        problems=["the pine nuts are missing"] if refused else [],
        fix="add slim pine nuts" if refused else "",
    )


def no_sleep():
    slept = []

    async def sleep(delay):
        slept.append(delay)

    return slept, sleep


def test_a_call_that_meets_529s_waits_and_tries_again():
    call, calls = scripted("529", "529", "PASS")
    slept, sleep = no_sleep()

    done = asyncio.run(ride_out_overloads(call, sleep=sleep))

    assert done.run.output.verdict == "PASS" and len(calls) == 3
    assert done.overloads == 2
    # exponential, jittered: attempt n waits about 30 s x n, between half and one and a half
    assert len(slept) == 2
    assert 15 <= slept[0] <= 45 and 30 <= slept[1] <= 90


def test_a_call_that_never_gets_through_raises_the_overload_after_its_attempts():
    call, calls = scripted(*(["529"] * 4))
    slept, sleep = no_sleep()

    with pytest.raises(ModelOverloadedError):
        asyncio.run(ride_out_overloads(call, attempts=4, sleep=sleep))

    assert len(calls) == 4 and len(slept) == 3  # the last attempt doesn't wait


def test_every_wait_is_said_out_loud_or_reported(capsys):
    """A judge phase that looks still is usually riding out a 529: it must say so."""
    call, _ = scripted("529", "PASS")
    asyncio.run(ride_out_overloads(call, sleep=no_sleep()[1]))
    assert "judge overloaded (529), retry 1 in" in capsys.readouterr().out

    heard = []
    call, _ = scripted("529", "529", "PASS")
    asyncio.run(ride_out_overloads(call, sleep=no_sleep()[1],
                                   on_retry=lambda attempt, delay: heard.append(attempt)))
    assert heard == [1, 2] and capsys.readouterr().out == ""  # the callback replaces the print


def test_other_errors_are_not_retried():
    async def call():
        raise ValueError("a bad image")

    with pytest.raises(ValueError, match="bad image"):
        asyncio.run(ride_out_overloads(call))


# --- the verdict store --------------------------------------------------------------------


def a_png(path, color="white"):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (4, 4), color).save(path)
    return path


@pytest.fixture
def fake_judge(monkeypatch):
    """The judge call, faked: answers from a script and counts its calls."""
    state = SimpleNamespace(verdicts=[], calls=[])

    async def judge(agent, image, **kwargs):
        state.calls.append(str(image))
        verdict = state.verdicts[min(len(state.calls), len(state.verdicts)) - 1]
        review = a_review(verdict)
        review.garnish_notes = ["faint chili"]
        return SimpleNamespace(
            output=review,
            usage=SimpleNamespace(input_tokens=100, output_tokens=20),
        )

    monkeypatch.setattr(judge_module, "judge", judge)
    return state


def test_the_same_image_is_judged_once_and_the_verdict_is_kept(tmp_path, fake_judge):
    fake_judge.verdicts = ["RETRY"]
    path = a_png(tmp_path / "media" / "dish.png")
    store = VerdictStore(tmp_path / "run" / "verdicts.json")

    first = asyncio.run(store.judge(None, path, brief="a brief", model=BRIEF_MODEL))
    again = asyncio.run(store.judge(None, path, brief="a brief", model=BRIEF_MODEL))

    assert first.review.verdict == "RETRY" and first.cached is False and first.judge_ms >= 0
    assert again.cached is True and again.review.verdict == "RETRY"
    assert len(fake_judge.calls) == 1 and store.calls == 1 and store.hits == 1
    assert (store.path.parent / "verdicts.tmp").exists() is False  # written whole, in one step


def test_another_brief_or_another_judge_is_another_verdict(tmp_path, fake_judge):
    fake_judge.verdicts = ["RETRY", "PASS", "RETRY"]
    path = a_png(tmp_path / "dish.png")
    store = VerdictStore()

    asyncio.run(store.judge(None, path, brief="a brief", model=BRIEF_MODEL))
    asyncio.run(store.judge(None, path, brief="another brief", model=BRIEF_MODEL))
    asyncio.run(store.judge(None, path, brief="a brief", model="someone/else"))

    assert len(fake_judge.calls) == 3 and store.hits == 0


def test_a_store_reopened_from_its_file_answers_without_a_call(tmp_path, fake_judge):
    fake_judge.verdicts = ["PASS"]
    path = a_png(tmp_path / "dish.png")
    file = tmp_path / "verdicts.json"
    asyncio.run(VerdictStore(file).judge(None, path, brief="a brief", model=BRIEF_MODEL))

    reopened = VerdictStore(file)
    judgement = asyncio.run(reopened.judge(None, path, brief="a brief", model=BRIEF_MODEL))

    assert len(fake_judge.calls) == 1 and reopened.hits == 1
    assert judgement.cached and judgement.review.verdict == "PASS"
    assert judgement.review.garnish_notes == ["faint chili"]  # the notes survive the round trip
    assert list(json.loads(file.read_text())) == [reopened.identity(path.read_bytes(), "a brief", BRIEF_MODEL)]


def test_the_store_counts_what_the_judge_cost(tmp_path, fake_judge):
    fake_judge.verdicts = ["PASS", "RETRY"]
    store = VerdictStore()
    for name in ("a.png", "b.png"):
        asyncio.run(store.judge(None, a_png(tmp_path / name, name[0] == "a" and "white" or "black"),
                                brief="b", model="m"))

    assert store.calls == 2 and store.tokens == [200, 40]


def test_a_judgement_keeps_the_review_and_its_time():
    judgement = Judgement(Review(verdict="PASS", problems=[], fix=""), judge_ms=1234.0)

    assert judgement.review.verdict == "PASS" and judgement.judge_ms == 1234.0
    assert Judgement(Review(verdict="PASS", problems=[], fix="")).cached is False
