"""Tune round v4 — deep vs hybrid under the two-tier judge, steam dropped.

Director's decisions of 2026-12-20 (after tune v3):

- Judge calibration goes with the two-tier brief ONLY — no ingredient
  inflation: a missing/wrong DEFINING component is a RETRY, a missing GARNISH
  is a PASS with a garnish note (`pipeline/judge.py` dish_brief(tiers)).
- Hot/cold and steam are dropped from the visual contract everywhere (steam
  rendering is unreliable, especially in the deep style); the record's `hot`
  column stays data.
- Storybook leaves the comparison; the contest is the third road's two
  variants: s3b_deep (all-illustration, hyper-detailed materials) vs
  s3a_hybrid (illustrated scene, photoreal dish materials).

Grid: 3 recipes x 2 styles x 2 seeds = 12 renders. Component glosses are the
director's canon, steam-free (the lagane gloss is theirs, verbatim). Same
robustness as the casting and tune v3: receipts, resume, lazy endpoint,
judge retry with exponential backoff, circuit breaker.

    uv run python scripts/tune_style_v4.py           # dry run: prints prompts and the two-tier briefs
    uv run python scripts/tune_style_v4.py --live    # about 0.15-0.25 USD on one Endpoint session
    uv run python scripts/tune_style_v4.py --live --resume casting/runs/<run_id>-tune-v4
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
from pipeline.judge import dish_brief, image_judge_for, judge
from pipeline.media import ImageGenerator
from pipeline.settings import ROOT

RECIPES = ["041", "053", "095"]
SEEDS = [7, 8]

# Component glosses, steam-free (the steam components of tune v3 are gone).
# The 095 pasta gloss is the director's canon, verbatim.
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
    ],
    "095": [
        "lagane: wide flat pasta ribbons broken into shorter pieces, like "
        "broad tagliatelle, with lightly rippled edges",
        "whole pale-yellow chickpeas with their skins intact, nestled against "
        "the ribbons",
        "a whisper of red chili",
        "thick and hearty, a few ribbons lifted with chickpeas resting on the folds",
    ],
}

# The two-tier canon — the engineer's proposal, confirmed (or corrected) by
# the director before the live run. At batch time these tiers join the
# `components` column of the CSV (rule 7: the culinary canon is the user's).
TIERS = {
    "041": {
        # director's correction 1 (2026-12-20): a single plated wedge is NOT
        # essential — the whole tart with a slice cut from it is acceptable,
        # so the slice plating is a garnish, not a defining component
        "defining": [
            "golden shortcrust pastry with the thick pale-golden custard layer "
            "visible in the cut side",
            "slim ivory pine nuts studded into the browned crust",
        ],
        "garnish": [
            "a light dry dusting of white icing sugar over the lid",
            "the slice plated as a wedge — a whole tart with a slice cut from "
            "it is equally acceptable",
        ],
    },
    "053": {
        "defining": [
            "little ear-shaped orecchiette pasta (concave cups with a domed back)",
            "dark green turnip tops tossed through the pasta",
            "a mounded toss served in a shallow bowl",
        ],
        "garnish": [
            "slivers of melted anchovy among the greens",
            "thin red chili rings",
        ],
    },
    "095": {
        "defining": [
            "wide flat lagane ribbons broken into shorter pieces, with lightly "
            "rippled edges",
            "whole pale-yellow chickpeas tangled with the ribbons in the bowl",
        ],
        "garnish": ["a whisper of red chili", "a hearty, thick texture"],
    },
}

SCENE = (
    "on a rustic wooden table, a vintage Italian credenza and a few kitchen "
    "cabinets softly blurred in the background, warm morning light"
)

STYLE_PREFIXES = {
    # the third road, all-illustration with hyper-detailed materials
    "s3b_deep": (
        "hyper-detailed food illustration with photorealistic material "
        "rendering: every ingredient drawn with its true textures and colors "
        "inside a softly painted storybook scene"
    ),
    # the third road, split worlds: illustrated scene, photoreal dish
    "s3a_hybrid": (
        "warm hand-painted storybook scene, the table and background softly "
        "illustrated, while the dish itself is rendered with true-to-life "
        "materials: real custard gloss, matte icing sugar, rough pasta "
        "surfaces, true ingredient colors"
    ),
}

FROZEN_NEGATIVES = {
    "041": "pine branches, fir branches, evergreen branches, pinecones, thick white frosting, jam filling",
    "053": "human ears, turnip roots, whole fish",
    "095": "baked lasagna layers, red tomato sauce, white beans, watery soup",
}

JUDGE_ATTEMPTS = 6
JUDGE_BACKOFF_S = 30
CIRCUIT_BREAKER = 2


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


def description(rid: str) -> str:
    body = "; ".join(COMPONENTS[rid])
    return f"The dish, component by component: {body}."


def variant_prompt(rid: str, style: str) -> str:
    return f"{STYLE_PREFIXES[style]}. {description(rid)} {SCENE}"


def variant_negatives(rid: str) -> str:
    # both styles render true-to-life materials, so "photographic" stays out
    return f"{settings.DISH_NEGATIVE_PROMPT}, {FROZEN_NEGATIVES[rid]}"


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
        out = ROOT / "casting" / "runs" / f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-tune-v4"
        out.mkdir(parents=True, exist_ok=True)
        run_id = out.name
    print(f"run_id: {run_id}  ({'LIVE' if live else 'DRY RUN — no GPU started'})", flush=True)

    styles = list(STYLE_PREFIXES)
    grid = [(rid, style, seed) for rid in RECIPES for style in styles for seed in SEEDS]

    if not live:
        for rid in RECIPES:
            print(f"\n=== {rid} {recs[rid]['recipe']} — two-tier brief ===")
            print(dish_brief(recs[rid], TIERS[rid]))
            for style in styles:
                print(f"\n-- {style} --")
                print(f"prompt: {variant_prompt(rid, style)}")
                print(f"negatives: {variant_negatives(rid)}")
        print(f"\nDRY RUN: {len(grid)} renders on one warm Endpoint, ~0.15-0.25 USD.")
        return

    manifest_path = out / "manifest.json"
    results, judged_keys = [], set()
    if manifest_path.exists():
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
            "purpose": "tune v4: deep vs hybrid under the two-tier judge, steam dropped",
            "component_glosses": COMPONENTS,
            "tiers": TIERS,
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
                generator.negative_prompt = variant_negatives(rid)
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

    judges = {rid: image_judge_for(recs[rid], TIERS[rid]) for rid in RECIPES}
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
            "negative_prompt": variant_negatives(rid),
            "path": str(item["path"]),
            "verdict": run.output.verdict,
            "problems": run.output.problems, "fix": run.output.fix,
            "garnish_notes": run.output.garnish_notes,
        })
        garn = f"  garnish: {'; '.join(run.output.garnish_notes)}" if run.output.garnish_notes else ""
        print(f"{label}: {run.output.verdict}{garn}", flush=True)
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
