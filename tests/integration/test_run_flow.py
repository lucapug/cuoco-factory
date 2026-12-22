"""The run as a whole: the real agents and tools, scripted models, faked GPU.

A unit test checks one piece alone. This checks the wiring between the
pieces, which is what a change elsewhere in the repository breaks first: that
the record's canon is what the generator renders, that the judge's verdicts
open the gate to the voice, that the endpoint stops before the voice Job
starts, and that the trace carries all of it. Only what leaves the process is
replaced (see conftest.py), so nothing costs anything and the result is the
same on every run.
"""

import json

from pipeline import gpu_utils, settings, trace
from pipeline.captions import srt
from pipeline.gpu_tools import ENDPOINT_PRICE
from pipeline.recipe_card import gate_speech

FIRST_SEED = settings.DISH_SEED  # the seeds of a run start here
OPTIONS = settings.DISH_OPTIONS  # renders in one dish batch
MAX_BATCHES = 3

# the calls the media agent can make, one step of its script each
PLAN = ("plan_recipe", {})
START = ("start_dish_endpoint", {})
STOP = ("stop_dish_endpoint", {})
VOICE = ("generate_voice", {})


def a_batch() -> list[tuple[str, dict]]:
    """One dish batch as the agent makes it: the tools take no prompt, it is the record's."""
    return [("generate_dish", {}), ("review_dish", {})]


def renders_of(*prompts: str) -> list[tuple[str, int]]:
    """(prompt, seed) of one batch per prompt: each prompt at the next seeds of the run."""
    return [
        (prompt, FIRST_SEED + batch * OPTIONS + i)
        for batch, prompt in enumerate(prompts)
        for i in range(OPTIONS)
    ]


# --- what the agent's instructions order ----------------------------------------------------


def test_a_pass_in_the_first_batch_ends_with_a_voice(factory):
    record, prompt = factory.record, factory.prompt

    run = factory.play([PLAN, START, *a_batch(), STOP, VOICE], judge="RETRY RETRY PASS")

    assert run.result.output == "done"
    # every model call of the run, across the three agents, in order
    assert run.calls == [
        "agent:plan_recipe",
        "planner",
        "agent:start_dish_endpoint",
        "agent:generate_dish",
        "agent:review_dish",
        "judge:RETRY",
        "judge:RETRY",
        "judge:PASS",
        "agent:stop_dish_endpoint",
        "agent:generate_voice",
    ]
    # and what the run did, in order: the endpoint, one batch, then the stop, then the voice
    assert run.events == [
        "endpoint:ready",
        *(f"render:{FIRST_SEED + i}" for i in range(OPTIONS)),
        "endpoint:stop",
        "endpoint:stopped",
        f"voice:{record['voice_line']}",
    ]
    # the record's canon is what was rendered, once per seed of the batch; the
    # plan carries no dish prompt any more
    assert run.card.dish_prompt == prompt and "dish_prompt" not in run.card.plan.model_dump()
    assert run.renders == renders_of(prompt)
    # the judge saw the rendered files, and stopped at the first PASS
    assert len(run.images_shown) == 3
    assert all(data.startswith(b"\x89PNG") for data in run.images_shown)
    assert [dish.path for dish in run.card.dishes if dish.path in run.card.reviews] == [
        dish.path for dish in run.card.dishes[:3]
    ]
    assert run.card.passed_dish() == run.card.dishes[2].path
    assert run.spoken == [record["voice_line"]]


def test_without_a_pass_the_gate_refuses_the_voice_even_if_the_agent_asks(factory):
    prompt = factory.prompt
    # no dish passed, and the agent asks for the voice before it stopped the endpoint
    steps = [PLAN, START, *a_batch(), VOICE, STOP]

    run = factory.play(steps, judge="RETRY " * OPTIONS)

    assert run.card.passed_dish() is None and len(run.card.reviews) == OPTIONS
    # the refusal is what the agent read: no Job, no voice
    assert run.answers_to("generate_voice") == [gate_speech(run.card)]
    assert "no dish got PASS" in gate_speech(run.card)
    assert run.spoken == [] and run.card.voice is None
    assert run.events[-2:] == ["endpoint:stop", "endpoint:stopped"]


def test_a_retry_batch_renders_new_seeds_on_the_same_endpoint(factory):
    """The judge's fixes never rewrite the prompt: the retry is the same canon at new seeds."""
    record, prompt = factory.record, factory.prompt

    run = factory.play(
        [PLAN, START, *a_batch(), *a_batch(), STOP, VOICE],
        judge="RETRY " * OPTIONS + "RETRY PASS",
    )

    assert run.renders == renders_of(prompt, prompt)
    assert run.card.dish_batches == 2
    assert run.card.passed_dish() == run.card.dishes[OPTIONS + 1].path
    assert run.spoken == [record["voice_line"]]
    # one endpoint for the whole run: started once, stopped once, after the last render
    assert run.events.count("endpoint:ready") == 1 and run.events.count("endpoint:stop") == 1
    last_render = f"render:{FIRST_SEED + 2 * OPTIONS - 1}"
    assert run.events.index("endpoint:stop") > run.events.index(last_render)


def test_when_no_batch_passes_the_batches_run_out_and_there_is_no_voice(factory):
    prompt = factory.prompt
    # the agent asks for a fourth batch and for the voice anyway
    steps = [PLAN, START, *a_batch() * MAX_BATCHES, *a_batch(), VOICE, STOP]

    run = factory.play(steps, judge="RETRY " * (MAX_BATCHES * OPTIONS))

    assert len(run.card.dishes) == MAX_BATCHES * OPTIONS == len(run.renders)
    assert run.card.passed_dish() is None
    assert len(run.card.reviews) == MAX_BATCHES * OPTIONS
    # both refusals reached the agent, in so many words
    assert run.answers_to("generate_dish")[-1].startswith("Stop: no dish batches left")
    assert run.answers_to("generate_voice") == [gate_speech(run.card)]
    assert run.spoken == [] and run.card.voice is None
    assert run.events[-2:] == ["endpoint:stop", "endpoint:stopped"]


# --- the trace ----------------------------------------------------------------------------


def test_the_trace_is_saved_and_uploaded_with_the_assets(factory, monkeypatch):
    record, prompt = factory.record, factory.prompt
    run = factory.play([PLAN, START, *a_batch(), STOP, VOICE], judge="RETRY RETRY PASS")
    card = run.card
    uploads = []  # every aws s3 call, as (command, from, to)
    monkeypatch.setattr(settings, "BUCKET", "bucket-test")
    monkeypatch.setattr(trace, "s3", lambda *args: uploads.append(args))

    path = trace.save_trace(
        card, "test-run", usage=run.result.usage, agent_output=run.result.output
    )

    assert path == card.media_dir.parent / "trace.json"
    saved = json.loads(path.read_text())  # what went to the file, and to the bucket
    assert saved["schema_version"] == 3 and saved["run_id"] == "test-run"
    assert saved["plan"] == card.plan.model_dump() and saved["record"] == record
    assert [(d["seed"], d["verdict"]) for d in saved["dishes"]] == (
        [(FIRST_SEED, "RETRY"), (FIRST_SEED + 1, "RETRY"), (FIRST_SEED + 2, "PASS")]
        + [(FIRST_SEED + i, None) for i in range(3, OPTIONS)]
    )
    assert saved["dishes"][0]["path"] == f"dish_seed{FIRST_SEED}.png"
    # every option: its fingerprint, render time, the judge's time, garnish notes
    first = saved["dishes"][0]
    assert len(first["sha256"]) == 64 and first["gen_s"] >= 0
    assert first["judge_ms"] >= 0 and first["cached"] is False
    assert first["garnish_notes"] == [] and saved["dishes"][-1]["judge_ms"] is None
    # the canon as the trace shows it: the prompt it assembles and the judge's checklist
    assert saved["canon"]["dish_prompt"] == prompt
    assert "custard layer visible in the cut side" in saved["canon"]["defining"][0]
    assert "icing sugar" in saved["canon"]["garnish"][0]
    assert saved["voice"] == "voice-fake.wav" and saved["agent_output"] == "done"
    assert saved["captions"] == {
        "default": "en",
        "it": record["voice_line"],
        "en": card.plan.caption_en,
        "duration_s": 1.4,
        "srt_it": srt(record["voice_line"], 1.4),
        "srt_en": srt(card.plan.caption_en, 1.4),
    }
    # the GPU substitution is in the trace, and so is the endpoint's cost, on
    # the platform the endpoint landed on
    assert [e["event"] for e in saved["gpu_events"]] == ["gpu_fallback"]
    assert saved["gpu_events"][0]["requested"] == settings.DISH_GPU_REQUESTED
    (raw,) = gpu_utils.costs  # the ledger the trace reads: one GPU use, the endpoint
    assert raw["usd"] == raw["seconds"] * ENDPOINT_PRICE / 3600
    assert saved["gpu_costs"] == [
        {
            "item": "sana endpoint [gpu-fake]",
            "seconds": round(raw["seconds"], 1),
            "usd_per_hour": ENDPOINT_PRICE,
            "usd": round(raw["usd"], 4),
        }
    ]
    # and which spot rate priced them
    assert saved["prices"]["source"] == "pinned" and saved["prices"]["usd_per_hour"] == ENDPOINT_PRICE
    assert saved["gpu_total_usd"] == saved["gpu_costs"][0]["usd"]
    # every model call is counted: planner 1, judge 3, media agent 6 (the last one is its answer)
    assert saved["usage"]["requests"] == 10 and saved["usage"]["total_tokens"] > 0

    # uploaded: the trace first, then every asset; the Job's request stays local
    names = sorted(p.name for p in card.media_dir.iterdir())
    assert len(names) == OPTIONS + 2 and "voice-fake-request.json" in names
    remote = "s3://bucket-test/cuoco/runs/test-run/"
    assert uploads == [("cp", str(path), f"{remote}trace.json")] + [
        ("cp", str(card.media_dir / name), f"{remote}{name}")
        for name in names
        if not name.endswith("-request.json")
    ]
