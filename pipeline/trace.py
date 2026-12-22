"""The per-record trace: why this cost, why this long (the Observability seed).

One trace per run: the record and its component canon, the plan, every dish
option with its seed, fingerprint, render time and judge verdict (with its own
time and garnish notes), the voice line and its captions, the token usage and
the GPU cost report at the spot rate the run was priced with. Saved locally
next to the media and uploaded to the capstone bucket under
cuoco/runs/<run_id>/.
"""

import json
from pathlib import Path

from pipeline import gpu_tools, settings
from pipeline.canon import CanonError, dish_prompt_for, tiers
from pipeline.gpu_tools import GPU_EVENTS
from pipeline.gpu_utils import costs as cost_ledger, s3


def canon_block(record: dict) -> dict | None:
    """The record's canon as the trace shows it: the dish prompt it assembles
    and the judge's two-level checklist. None for a record without a canon."""
    try:
        checklist = tiers(record)
    except CanonError:
        return None
    return {
        "dish_prompt": dish_prompt_for(record),
        "defining": checklist["defining"],
        "garnish": checklist["garnish"],
    }


def build_trace(card, run_id: str, usage=None, agent_output=None, *, costs=None, prices=None) -> dict:
    """The trace dict for one run (card is a recipe_card.Card). costs and
    prices default to this process's ledger; a batch hands in the record's
    share of its Endpoint sessions."""
    ledger = cost_ledger if costs is None else costs
    return {
        # 2: dishes became the options of a batch (batch, seed); captions added
        # 3 (2026-12-21): the dish prompt is the record's canon (`canon`), and
        # every option carries its fingerprint, render time, judge time and
        # garnish notes — the p95 per asset counts the judge, not just the GPU
        "schema_version": 3,
        "run_id": run_id,
        "record": card.record,
        "canon": canon_block(card.record),
        "plan": card.plan.model_dump() if card.plan else None,
        "dishes": [
            {
                "batch": dish.batch,
                "seed": dish.seed,
                "path": Path(dish.path).name,
                "sha256": dish.sha256,
                "gen_s": dish.gen_s,
                **judged(card.reviews.get(dish.path)),
            }
            for dish in card.dishes
        ],
        "voice": Path(card.voice).name if card.voice else None,
        "captions": card.captions(),
        "judge_model": settings.JUDGE_MODEL,
        "agent_output": agent_output,
        "usage": {
            "total_tokens": getattr(usage, "total_tokens", None),
            "requests": getattr(usage, "requests", None),
        },
        "gpu_costs": [
            {
                "item": c["item"],
                "seconds": round(c["seconds"], 1),
                "usd_per_hour": c["usd_per_hour"],
                "usd": round(c["usd"], 4),
            }
            for c in ledger
        ],
        "gpu_total_usd": round(sum(c["usd"] for c in ledger), 4),
        # the spot rate the costs were priced with, and whether it was read live
        "prices": dict(gpu_tools.PRICES if prices is None else prices),
        # why this GPU: planned vs actual, preemptions and fallbacks
        "gpu_events": GPU_EVENTS,
        "dish_gpu_requested": settings.DISH_GPU_REQUESTED,
    }


def judged(judgement) -> dict:
    """One option's verdict as the trace keeps it (None while unreviewed)."""
    if judgement is None:
        return {"verdict": None, "problems": None, "fix": None, "garnish_notes": None,
                "judge_ms": None, "cached": None}
    review = judgement.review
    return {
        "verdict": review.verdict,
        "problems": review.problems,
        "fix": review.fix,
        "garnish_notes": review.garnish_notes,
        "judge_ms": judgement.judge_ms,
        "cached": judgement.cached,
    }


def save_trace(card, run_id: str, usage=None, agent_output=None) -> Path:
    """Write trace.json next to the media and upload it with the assets to the bucket."""
    trace = build_trace(card, run_id, usage, agent_output)
    path = card.media_dir.parent / "trace.json"  # next to media/, not inside it
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(trace, indent=2))

    if settings.BUCKET:
        remote = f"cuoco/runs/{run_id}/"
        s3("cp", str(path), f"s3://{settings.BUCKET}/{remote}trace.json")
        media = card.media_dir
        names = sorted(p.name for p in media.iterdir()) if media.is_dir() else []
        for name in names:
            if name != "trace.json" and not name.endswith("-request.json"):
                s3("cp", str(card.media_dir / name), f"s3://{settings.BUCKET}/{remote}{name}")
        print(f"trace and assets uploaded to s3://{settings.BUCKET}/{remote}")
    return path
