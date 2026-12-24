"""Mid-field keyframe probe (two-movement clip, director's via of 2026-12-23):
renders the 095 scene at the clip's own aspect (832x480) with the plate right
of center at about half the frame width, so the planned zoom-out + pan lands
with room on the left for the nonna sprite. The component canon, the style and
the negative prompt are the dish's — only the framing language changes.
Options pattern: DISH_OPTIONS seeds, the two-level judge filters canon
fidelity, the framing pick is the director's (engineer shortlists).

    uv run python scripts/keyframe_midfield.py   # endpoint lazy start/stop
"""

import argparse
import asyncio
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageStat

from pipeline import gpu_tools, gpu_utils, settings, judge
from pipeline.canon import canon_for, tiers
from pipeline.media import ImageGenerator

RECORD_ID = "095"


def load_record(record_id: str) -> dict:
    with open(settings.ROOT / "data" / "recipes_100.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["id"] == record_id:
                return row
    raise SystemExit(f"record {record_id} not found")


def keyframe_prompt(record: dict) -> str:
    """Round 3 (director's pick beta): the SCENE is the grammatical subject and
    the dish a distant element on the table — round 2's dish-as-subject wording
    pulled Sana back into the beauty-shot close-up. "Food photography" in the
    style prefix pushes the same way, so the keyframe says scene photography.
    The component gloss stays (tune v4: component-by-component keeps the dish
    composed) — the tension to fight is framing vs dish detail."""
    gloss = "; ".join(c.look for c in canon_for(record))
    style = settings.STYLE_PREFIX.replace("food photography", "scene photography")
    return (
        f"{style}. A rustic Italian kitchen with a long wooden table, seen "
        "from across the room in warm morning light. Far from the camera, on "
        "the table, a small plate of lagane e ceci. The dish, component by "
        f"component: {gloss}. A vintage Italian credenza and kitchen cabinets "
        "softly blurred in the background"
    )


def letterboxed(path: Path) -> bool:
    """Baked-in black bars: round 1's 832x480 seed 7 rendered a widescreen
    image inside the canvas (Sana aspect drift at unusual sizes)."""
    with Image.open(path) as im:
        g = im.convert("L")
        top = ImageStat.Stat(g.crop((0, 0, g.width, 40))).mean[0]
        bottom = ImageStat.Stat(g.crop((0, g.height - 40, g.width, g.height))).mean[0]
    return top < 12 or bottom < 12


async def judge_all(record: dict, paths: list[Path]) -> list[dict]:
    """The two-level judge on every option, sequential, riding out overloads."""
    ts = tiers(record)
    agent = judge.image_judge_for(record, ts)
    results = []
    for path in paths:
        started = time.monotonic()
        call = await judge.ride_out_overloads(lambda: judge.judge(agent, path))
        review = call.run.output
        results.append(
            {
                "path": str(path),
                "verdict": review.verdict,
                "problems": list(review.problems),
                "garnish_notes": list(review.garnish_notes),
                "ms": round(call.ms),
                "overloads": call.overloads,
            }
        )
        print(
            f"{path.name}: {review.verdict} ({round(time.monotonic() - started, 1)} s, "
            f"{call.overloads} overloads)",
            flush=True,
        )
    return results


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--size", default="1024x576", help="WxH render size (round 1 used 832x480: letterboxed seeds)")
    ap.add_argument("--options", type=int, default=settings.DISH_OPTIONS + 4)
    ap.add_argument("--run-id", default=f"keyframe-midfield-{RECORD_ID}")
    args = ap.parse_args()

    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    gpu_tools.refresh_prices()

    record = load_record(RECORD_ID)
    prompt = keyframe_prompt(record)
    run_dir = settings.RUNS_DIR / args.run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    gpu_tools.start_dish_endpoint()
    endpoint = gpu_tools.running_endpoint("sana")
    generator = ImageGenerator(
        endpoint.url,
        settings.SANA_MODEL,
        token=endpoint.token,
        size=args.size,
        steps=settings.DISH_STEPS,
        guidance=settings.DISH_GUIDANCE,
        negative_prompt=settings.DISH_NEGATIVE_PROMPT,
        out_dir=run_dir,
    )
    paths = []
    try:
        for i in range(args.options):
            seed = settings.DISH_SEED + i
            started = time.monotonic()
            path = Path(generator.generate_image_tool(prompt, prefix=f"key_s{seed}", seed=seed))
            paths.append(path)
            bars = " LETTERBOXED" if letterboxed(path) else ""
            print(f"seed {seed}: {path.name}{bars} ({round(time.monotonic() - started, 1)} s)", flush=True)
    finally:
        gpu_tools.stop_dish_endpoint()

    verdicts = asyncio.run(judge_all(record, paths))
    manifest = {
        "run_id": args.run_id,
        "at": datetime.now(timezone.utc).isoformat(),
        "record": RECORD_ID,
        "size": args.size,
        "steps": settings.DISH_STEPS,
        "guidance": settings.DISH_GUIDANCE,
        "prompt": prompt,
        "negative_prompt": settings.DISH_NEGATIVE_PROMPT,
        "verdicts": verdicts,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    passes = [v for v in verdicts if v["verdict"] == "PASS"]
    print(f"\n{len(passes)}/{len(verdicts)} PASS — manifest: {run_dir / 'manifest.json'}")
    gpu_utils.print_costs()


if __name__ == "__main__":
    main()
