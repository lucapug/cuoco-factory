"""Tune round v3 — the third road: illustrated scene, photoreal dish materials.

Follows the style casting (20261220T125836Z-style): the photoreal style
collapsed the dish composition (095 = chickpeas without pasta), so the
director picked the third road to test — the illustrated scene with
photorealistic MATERIAL rendering — together with the director's own
preventive mechanism: component grounding. Each dish description is ASSEMBLED
FROM ITS COMPONENTS, each component carrying one concrete look detail, so the
model cannot drop an ingredient the way it dropped the lagane.

The lagane gloss is the director's own canon, verbatim: "lagane = like wide
tagliatelle but broken (short pasta), with slightly rippled edges". Component
glosses become a CSV column (rule 7: the culinary canon is the user's
authority) only after the director's verdict; here they live in the script.

The judge already carries the new series rule (director's catch, 20 dic):
loose ingredients on the table outside the dish are a Must-not-show.

Grid: 3 recipes x 3 styles (s3a hybrid, s3b deep hybrid, storybook reference)
x 2 seeds = 18 renders. Same robustness as the casting: receipts (renders on
disk + verdicts in the manifest are reused), frozen descriptions (no planner
call: the component glosses ARE the plan), judge retry with exponential
backoff and a circuit breaker, endpoint started lazily and stopped before the
judge phase.

    uv run python scripts/tune_style_v3.py           # dry run: prints prompts, starts nothing on GPU
    uv run python scripts/tune_style_v3.py --live    # about 0.2-0.3 USD on one Endpoint session
    uv run python scripts/tune_style_v3.py --live --resume casting/runs/<run_id>-tune-v3
"""

import argparse
import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from pipeline import settings
from pipeline.gpu_tools import (
    endpoints,
    gpu_platform,
    start_dish_endpoint,
    stop_endpoints,
)
from pipeline.gpu_utils import delete_agent_endpoints, print_costs
from pipeline.judge import image_judge_for, judge
from pipeline.media import ImageGenerator
from pipeline.settings import ROOT

RECIPES = ["041", "053", "095"]
SEEDS = [7, 8]


def load_records(ids: list[str]) -> dict:
    import csv

    wanted = set(ids)
    found = {}
    with open(ROOT / "data" / "recipes_100.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["id"] in wanted:
                found[row["id"]] = row
    missing = wanted - set(found)
    if missing:
        raise ValueError(f"recipes not found: {sorted(missing)}")
    return found

# Component glosses — the director's canon (one look detail per component).
# 095's pasta gloss is the director's own wording, verbatim.
COMPONENTS = {
    "041": [
        "a wedge slice cut from a round torta della nonna, golden-brown baked "
        "shortcrust lid and base",
        "a thick pale-golden vanilla custard layer filling the cut side",
        "slim ivory pine nuts studded into the browned crust",
        "a light dry dusting of white icing sugar over the lid",
    ],
    "053": [
        "little ear-shaped orecchiette, each piece with a thumb-pressed hollow "
        "and a slightly domed back",
        "dark green turnip tops, wilted and glossy, tossed through the pasta",
        "slivers of melted anchovy glinting amber among the greens",
        "thin red chili rings scattered on top",
        "a curl of steam rising from the hot dish",
    ],
    "095": [
        "lagane: wide flat pasta ribbons broken into shorter pieces, like "
        "broad tagliatelle, with lightly rippled edges",
        "whole pale-yellow chickpeas with their skins intact, nestled against "
        "the ribbons",
        "a whisper of red chili",
        "thick and hearty, a few ribbons lifted with chickpeas resting on the folds",
        "a wisp of steam rising from the hot dish",
    ],
}

SCENE = (
    "on a rustic wooden table, a vintage Italian credenza and a few kitchen "
    "cabinets softly blurred in the background, warm morning light"
)

STYLE_PREFIXES = {
    # the third road: illustrated scene, photoreal dish materials
    "s3a_hybrid": (
        "warm hand-painted storybook scene, the table and background softly "
        "illustrated, while the dish itself is rendered with true-to-life "
        "materials: real custard gloss, matte icing sugar, rough pasta "
        "surfaces, true ingredient colors"
    ),
    # the same road, pushed further
    "s3b_deep": (
        "hyper-detailed food illustration with photorealistic material "
        "rendering: every ingredient drawn with its true textures and colors "
        "inside a softly painted storybook scene"
    ),
    # the current brand as the reference
    "storybook": settings.STYLE_PREFIX,
}

# v2 global negatives (settings) already carry the new series rule ("scattered
# food on the table, ingredients outside the plate") and the anti-signature
# tail from the casting; per-recipe negatives from the casting's frozen plan.
FROZEN_NEGATIVES = {
    "041": "pine branches, fir branches, evergreen branches, pinecones, thick white frosting, jam filling",
    "053": "human ears, turnip roots, whole fish",
    "095": "baked lasagna layers, red tomato sauce, white beans, watery soup",
}

JUDGE_ATTEMPTS = 6
JUDGE_BACKOFF_S = 30
CIRCUIT_BREAKER = 2


def description(rid: str) -> str:
    body = "; ".join(COMPONENTS[rid])
    return f"The dish, component by component: {body}."


def variant_prompt(rid: str, style: str) -> str:
    return f"{STYLE_PREFIXES[style]}. {description(rid)} {SCENE}"


def variant_negatives(rid: str, style: str) -> str:
    negatives = f"{settings.DISH_NEGATIVE_PROMPT}, {FROZEN_NEGATIVES[rid]}"
    if style == "storybook":  # only the reference keeps "photographic"
        negatives += ", photographic"
    return negatives


async def judge_with_retry(agent, image: Path, label: str):
    from pydantic_ai.exceptions import ModelOverloadedError

    for attempt in range(1, JUDGE_ATTEMPTS + 1):
        try:
            return await judge(agent, image)
        except ModelOverloadedError:
            if attempt == JUDGE_ATTEMPTS:
                raise
            backoff = JUDGE_BACKOFF_S * attempt
            print(f"    {label}: judge overloaded (529), retry {attempt}/{JUDGE_ATTEMPTS - 1} "
                  f"in {backoff}s", flush=True)
            await asyncio.sleep(backoff)


async def main(live: bool, resume_dir: str | None) -> None:
    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    recs = load_records(RECIPES)
    if resume_dir:
        out = Path(resume_dir)
        if not out.is_dir():
            raise SystemExit(f"resume dir not found: {out}")
        run_id = out.name
    else:
        out = ROOT / "casting" / "runs" / f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-tune-v3"
        out.mkdir(parents=True, exist_ok=True)
        run_id = out.name
    print(f"run_id: {run_id}  ({'LIVE' if live else 'DRY RUN — no GPU started'})", flush=True)

    styles = list(STYLE_PREFIXES)
    grid = [(rid, style, seed) for rid in RECIPES for style in styles for seed in SEEDS]

    if not live:
        for rid in RECIPES:
            print(f"\n=== {rid} {recs[rid]['recipe']} ===")
            for style in styles:
                print(f"\n-- {style} --")
                print(f"prompt: {variant_prompt(rid, style)}")
                print(f"negatives: {variant_negatives(rid, style)}")
        print(f"\nDRY RUN: {len(grid)} renders on one warm Endpoint, ~0.2-0.3 USD.")
        return

    manifest_path = out / "manifest.json"
    results, judged_keys = [], set()
    if manifest_path.exists():  # receipts: verdicts already paid for
        prior = json.loads(manifest_path.read_text()).get("results", [])
        results.extend(r for r in prior if r.get("verdict"))
        judged_keys = {(r["recipe"], r["variant"], r["seed"]) for r in results}
        print(f"manifest receipts: {len(results)} verdicts already in the manifest", flush=True)

    def existing_render(rid: str, style: str, seed: int) -> Path | None:
        hits = sorted(out.glob(f"{rid}-{style}-s{seed}_*.png"))
        return hits[-1] if hits else None

    to_render, to_judge = [], []
    for rid, style, seed in grid:
        if (rid, style, seed) in judged_keys:
            continue
        path = existing_render(rid, style, seed)
        if path is None:
            to_render.append((rid, style, seed))
        else:
            to_judge.append({"rid": rid, "style": style, "seed": seed, "path": path})

    def save_manifest(platform) -> None:
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "purpose": "tune v3: component-grounded descriptions, third-road styles "
                       "(illustrated scene, photoreal dish materials)",
            "component_glosses": COMPONENTS,
            "seeds": SEEDS,
            "scene_suffix": SCENE,
            "endpoint_platform": platform,
            "judge_model": settings.JUDGE_MODEL,
            "results": results,
        }, indent=2))

    start = time.monotonic()
    platform = None
    if to_render:
        try:
            await asyncio.to_thread(start_dish_endpoint)
            platform = gpu_platform("endpoint", endpoints["sana"].id)
            print(f"\nendpoint platform: {platform} — {len(to_render)} renders to go", flush=True)
            generator = ImageGenerator(
                endpoints["sana"].url,
                settings.SANA_MODEL,
                token=endpoints["sana"].token,
                size=settings.DISH_SIZE,
                steps=settings.DISH_STEPS,
                guidance=settings.DISH_GUIDANCE,
                out_dir=out,
            )
            for rid, style, seed in to_render:
                generator.negative_prompt = variant_negatives(rid, style)
                t0 = time.monotonic()
                path = generator.generate_image_tool(
                    variant_prompt(rid, style), prefix=f"{rid}-{style}-s{seed}", seed=seed)
                to_judge.append({"rid": rid, "style": style, "seed": seed, "path": Path(path),
                                 "gen_s": round(time.monotonic() - t0, 1)})
                print(f"{rid} {style} s{seed}: rendered in {to_judge[-1]['gen_s']} s", flush=True)
        finally:
            if platform is not None:
                stop_endpoints()
                delete_agent_endpoints()
                platform = None

    judges = {rid: image_judge_for(recs[rid]) for rid in RECIPES}
    circuit = 0
    for item in to_judge:
        rid, style, seed = item["rid"], item["style"], item["seed"]
        label = f"{rid} {style} s{seed}"
        try:
            run = await judge_with_retry(judges[rid], Path(item["path"]), label=label)
        except Exception as e:
            circuit += 1
            print(f"{label}: judge still failing ({type(e).__name__}) — verdict left pending", flush=True)
            if circuit >= CIRCUIT_BREAKER:
                print("circuit breaker: remaining verdicts left pending — "
                      "rerun with --resume when Token Factory recovers", flush=True)
                break
            continue
        circuit = 0
        results.append({
            "recipe": rid, "variant": style, "seed": seed,
            "prompt": variant_prompt(rid, style),
            "negative_prompt": variant_negatives(rid, style),
            "path": str(item["path"]),
            "verdict": run.output.verdict,
            "problems": run.output.problems, "fix": run.output.fix,
        })
        print(f"{label}: {run.output.verdict}", flush=True)
        save_manifest(platform)

    print_costs()
    save_manifest(platform)
    print(f"manifest: {manifest_path}", flush=True)

    print("\n=== verdict tally by variant ===", flush=True)
    for style in styles:
        rows = [r for r in results if r["variant"] == style]
        passed = sum(1 for r in rows if r["verdict"] == "PASS")
        total = sum(1 for _, st, _ in grid if st == style)
        pending = total - len(rows)
        print(f"{style:>12}: {passed}/{len(rows)} PASS"
              + (f", {pending} pending" if pending > 0 else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="generate on the Endpoint (default: dry run)")
    parser.add_argument("--resume", metavar="DIR", help="resume a crashed run's directory")
    args = parser.parse_args()
    asyncio.run(main(live=args.live, resume_dir=args.resume))
