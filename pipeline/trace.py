"""The per-record trace: why this cost, why this long (the Observability seed).

One trace per run: the record, the plan, every dish option with its seed and
judge verdict, the voice line and its captions, the token usage and the GPU
cost report. Saved locally next to the media and uploaded to the capstone
bucket under cuoco/runs/<run_id>/.
"""

import json
from pathlib import Path

from pipeline import settings
from pipeline.gpu_tools import GPU_EVENTS
from pipeline.gpu_utils import costs, s3


def build_trace(card, run_id: str, usage=None, agent_output=None) -> dict:
    """The trace dict for one run (card is a recipe_card.Card)."""
    return {
        # 2: dishes became the options of a batch (batch, seed); captions added
        "schema_version": 2,
        "run_id": run_id,
        "record": card.record,
        "plan": card.plan.model_dump() if card.plan else None,
        "dishes": [
            {
                "batch": dish.batch,
                "seed": dish.seed,
                "path": Path(dish.path).name,
                "prompt": dish.prompt,
                "verdict": (card.reviews[dish.path].verdict if dish.path in card.reviews else None),
                "problems": (
                    card.reviews[dish.path].problems if dish.path in card.reviews else None
                ),
                "fix": (card.reviews[dish.path].fix if dish.path in card.reviews else None),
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
            {"item": c["item"], "seconds": round(c["seconds"], 1), "usd": round(c["usd"], 4)}
            for c in costs
        ],
        "gpu_total_usd": round(sum(c["usd"] for c in costs), 4),
        # why this GPU: planned vs actual, preemptions and fallbacks
        "gpu_events": GPU_EVENTS,
        "dish_gpu_requested": settings.DISH_GPU_REQUESTED,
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
