"""Style casting for the dish illustrations: three renderings of the same scene.

Kept as the record of its run of 2026-12-20 (casting/runs/
20261220T125836Z-style/), not as a tool: its baseline read a dish prompt from
the planner, which no longer writes one (the dish prompt is the record's
component canon since 2026-12-21), so the script does not run as it is.

The director's question (2026-12-20): a finished dish is far more recognizable
in photorealism than in cartoon stylization — can the series keep its
illustrated cast and switch the DISH layer to photoreal food on a set kitchen
table (rustic wooden table, vintage credenza in the background)?

Design: one hand-written dish description per recipe, shared VERBATIM by all
style variants, so the differences come from the style language alone (the
same isolation rule as the chef casting). The planner supplies each recipe's
per-recipe negatives; its own prompt is rendered as the baseline reference
(what the batch would produce today). The anti-signature negative tail is the
v2 standard going forward (HW3 lesson: Sana signs corners systematically), so
every variant carries it; "photographic" stays in the negatives of the
storybook and painterly variants and LEAVES the photoreal one, whose style it
would fight.

Grid: 3 recipes (041, 053, 095) x (1 baseline + 3 styles) x 2 seeds = 24
images, every image judged by the pinned dish judge.

Decoupled and resumable (HW3 receipts, at image scale — learned the hard way
on 2026-12-20 when Token Factory flapped 529s for ~15 min):

- RENDERS FIRST on a lazily started endpoint, then the endpoint stops, then
  the JUDGES run without any GPU: a judge outage can never idle a billing
  endpoint, and a judge failure cannot block a render.
- Judge calls retry through 529 overloads with exponential backoff; two
  consecutive exhaustions trip a circuit breaker and the run closes with the
  remaining verdicts pending (the manifest records renders and verdicts
  separately).
- Every judged item is written to the manifest immediately; a rerun reuses
  renders found on disk AND verdicts already in the manifest.
- --resume reuses a crashed run's directory together with its
  frozen-plan.json (the planner is not deterministic; the frozen plan keeps
  the resumed renders consistent with the ones already on disk).

    uv run python scripts/style_casting.py           # dry run: prints prompts, starts nothing on GPU
    uv run python scripts/style_casting.py --live    # the casting: about 0.3-0.6 USD on one Endpoint session
    uv run python scripts/style_casting.py --live --resume casting/runs/<run_id>-style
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
from pipeline.planner import make_planner
from pipeline.settings import ROOT

RECIPES = ["041", "053", "095"]
SEEDS = [7, 8]  # the same seed across styles: prompt-only differences

# One dish description per recipe, hand-written from the record's plating and
# key ingredients, shared VERBATIM by every style variant. Shape follows the
# passing 041 prompt (2026-12-09 tune): the dish, its defining ingredients
# with one concrete look detail each, the plating.
DISH_DESCRIPTIONS = {
    "041": (
        "a wedge of torta della nonna on a cream plate: golden-brown baked pastry lid, "
        "a light dusting of white icing sugar as dry powder, slim ivory pine nuts studded "
        "on the crust, golden custard layer in the cut side"
    ),
    "053": (
        "a shallow bowl holding a mound of little ear-shaped orecchiette pasta tossed "
        "with dark green turnip tops, some pasta cups showing their thumb-pressed hollow, "
        "flecks of red chili scattered through the greens"
    ),
    "095": (
        "wide flat lagane ribbons tangled with whole pale-yellow chickpeas in a deep "
        "rustic bowl, thick and hearty, a few ribbons lifted with chickpeas resting on "
        "the folds and a whisper of red chili"
    ),
}

# The scene the director asked for: same composition for every style, only the
# style language changes.
SCENE = (
    "on a rustic wooden table, a vintage Italian credenza and a few kitchen "
    "cabinets softly blurred in the background, warm morning light"
)

STYLE_PREFIXES = {
    # the current brand, verbatim (pipeline/settings.STYLE_PREFIX)
    "storybook": settings.STYLE_PREFIX,
    # the director's proposal: real food, recognizable at a glance
    "photoreal": (
        "professional food photography, photorealistic textures and true-to-life "
        "colors, shallow depth of field, appetizing editorial look"
    ),
    # the bridge: real proportions and colors, painted the way the cast is drawn
    "painterly": (
        "rich painterly still life in gouache and oil, realistic proportions and "
        "true food colors, visible brushwork, warm gallery still-life mood"
    ),
}

# v2 global negatives: the series rules + the anti-signature tail (HW3: Sana
# signs corners and puts letters on props). "photographic" is appended per
# variant; the photoreal variant drops it.
BASE_NEGATIVES = "text, letters, numbers, signatures, watermarks, artist marks, logo, people"

JUDGE_ATTEMPTS = 6  # exponential backoff 30..150 s ≈ 7.5 min of ride-through per item
JUDGE_BACKOFF_S = 30
CIRCUIT_BREAKER = 2  # consecutive items exhausting every retry stop the judge phase


def records() -> dict:
    import csv

    wanted = set(RECIPES)
    found = {}
    with open(ROOT / "data" / "recipes_100.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["id"] in wanted:
                found[row["id"]] = row
    missing = wanted - set(found)
    if missing:
        raise ValueError(f"recipes not found: {sorted(missing)}")
    return found


async def judge_with_retry(agent, image: Path, label: str):
    """One judge call, retried through Token Factory overloads (529)."""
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
    recs = records()
    if resume_dir:
        out = Path(resume_dir)
        if not out.is_dir():
            raise SystemExit(f"resume dir not found: {out}")
        frozen = json.loads((out / "frozen-plan.json").read_text())
        plans = {
            rid: type("FrozenPlan", (), {
                "dish_prompt": frozen[rid]["baseline_prompt"],
                "negative_prompt": frozen[rid]["negative_prompt"],
            })()
            for rid in RECIPES
        }
        run_id = out.name
        print(f"run_id: {run_id}  (RESUME, frozen plan; {'LIVE' if live else 'DRY'})", flush=True)
    else:
        out = ROOT / "casting" / "runs" / f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-style"
        out.mkdir(parents=True, exist_ok=True)
        run_id = out.name
        print(f"run_id: {run_id}  ({'LIVE' if live else 'DRY RUN — no GPU started'})", flush=True)
        # the planner writes each recipe's per-recipe negatives and the baseline
        # prompt; frozen to JSON so a resumed run stays consistent with the
        # renders this plan already produced
        plans = {}
        planner = make_planner()
        for rid in RECIPES:
            rec = recs[rid]
            plans[rid] = (await planner.run(
                f"recipe: {rec['recipe']}\nregion: {rec['region']}\ncourse: {rec['course']}\n"
                f"key ingredients: {rec['key_ingredients']}\nplating: {rec['plating']}\n"
                f"served: {rec['hot']}\nvoice line (not yours to change): {rec['voice_line']}"
            )).output
        (out / "frozen-plan.json").write_text(json.dumps(
            {rid: {"baseline_prompt": plans[rid].dish_prompt,
                   "negative_prompt": plans[rid].negative_prompt} for rid in RECIPES},
            indent=2,
        ))

    for rid in RECIPES:
        print(f"[{rid}] planner negatives: {plans[rid].negative_prompt or '(none)'}", flush=True)

    def variant_prompt(rid: str, style: str) -> str:
        if style == "baseline":
            return plans[rid].dish_prompt
        return f"{STYLE_PREFIXES[style]}. {DISH_DESCRIPTIONS[rid]}. {SCENE}"

    def variant_negatives(rid: str, style: str) -> str:
        tail = f", {plans[rid].negative_prompt.strip()}" if plans[rid].negative_prompt.strip() else ""
        if style == "baseline":
            return f"{settings.DISH_NEGATIVE_PROMPT}{tail}"
        if style == "photoreal":
            return f"{BASE_NEGATIVES}{tail}"  # no "photographic": it is the style here
        return f"{BASE_NEGATIVES}, photographic{tail}"

    styles = ["baseline", "storybook", "photoreal", "painterly"]
    grid = [(rid, style, seed) for rid in RECIPES for style in styles for seed in SEEDS]

    def existing_render(rid: str, style: str, seed: int) -> Path | None:
        hits = sorted(out.glob(f"{rid}-{style}-s{seed}_*.png"))
        return hits[-1] if hits else None

    if not live:
        print(f"\ngrid: {len(RECIPES)} recipes x {len(styles)} variants x {len(SEEDS)} seeds = {len(grid)} images")
        for rid in RECIPES:
            print(f"\n=== {rid} {recs[rid]['recipe']} ===")
            for style in styles:
                print(f"\n-- {style} --")
                print(f"prompt: {variant_prompt(rid, style)}")
                print(f"negatives: {variant_negatives(rid, style)}")
        print(f"\nDRY RUN: {len(grid)} renders planned on one warm Endpoint, ~0.3-0.6 USD "
              "plus a few cents of judge. Re-run with --live to generate.")
        return

    judges = {rid: image_judge_for(recs[rid]) for rid in RECIPES}
    start = time.monotonic()
    manifest_path = out / "manifest.json"

    # receipts: renders on disk AND verdicts already paid for
    results, judged_keys = [], set()
    if manifest_path.exists():
        prior = json.loads(manifest_path.read_text()).get("results", [])
        results.extend(r for r in prior if r.get("verdict"))
        judged_keys = {(r["recipe"], r["variant"], r["seed"]) for r in results}
        print(f"manifest receipts: {len(results)} verdicts already in the manifest", flush=True)

    # what the grid still owes: unrendered items, and rendered-but-unjudged ones
    to_render, to_judge = [], []
    for rid, style, seed in grid:
        if (rid, style, seed) in judged_keys:
            continue
        path = existing_render(rid, style, seed)
        if path is None:
            to_render.append((rid, style, seed))
        else:
            to_judge.append({"rid": rid, "style": style, "seed": seed, "path": path,
                             "resumed_render": True})

    def save_manifest(platform) -> None:
        summary = {
            "run_id": run_id,
            "purpose": "dish style casting: storybook vs photoreal vs painterly, director's decision pending",
            "seeds": SEEDS,
            "scene_suffix": SCENE,
            "endpoint_platform": platform,
            "judge_model": settings.JUDGE_MODEL,
            "elapsed_s": round(time.monotonic() - start, 1),
            "results": results,
        }
        manifest_path.write_text(json.dumps(summary, indent=2))

    platform = None
    if to_render:  # render phase: the only one that needs (and bills) the endpoint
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
                prompt = variant_prompt(rid, style)
                t0 = time.monotonic()
                path = generator.generate_image_tool(prompt, prefix=f"{rid}-{style}-s{seed}", seed=seed)
                to_judge.append({"rid": rid, "style": style, "seed": seed, "path": Path(path),
                                 "resumed_render": False, "gen_s": round(time.monotonic() - t0, 1)})
                print(f"{rid} {style} s{seed}: rendered in {to_judge[-1]['gen_s']} s", flush=True)
        finally:
            if platform is not None:  # the judge phase needs no GPU: stop billing now
                stop_endpoints()
                delete_agent_endpoints()
                platform = None

    # judge phase: no GPU involved; a judge outage rides the backoff and, if it
    # will not end, leaves the verdicts pending for the next --resume
    circuit = 0
    for item in to_judge:
        rid, style, seed = item["rid"], item["style"], item["seed"]
        label = f"{rid} {style} s{seed}"
        try:
            run = await judge_with_retry(judges[rid], Path(item["path"]), label=label)
        except Exception as e:  # the API would not serve this item in time
            circuit += 1
            print(f"{label}: judge still failing ({type(e).__name__}) — verdict left pending", flush=True)
            if circuit >= CIRCUIT_BREAKER:
                print(f"circuit breaker: {len(to_judge) - to_judge.index(item) - 1} verdicts "
                      "left pending — rerun with --resume when Token Factory recovers", flush=True)
                break
            continue
        circuit = 0
        results.append({
            "recipe": rid, "variant": style, "seed": seed,
            "prompt": variant_prompt(rid, style),
            "negative_prompt": variant_negatives(rid, style),
            "path": str(item["path"]),
            "resumed_render": item.get("resumed_render", False),
            "gen_s": item.get("gen_s", 0.0),
            "verdict": run.output.verdict,
            "problems": run.output.problems, "fix": run.output.fix,
        })
        print(f"{label}: {run.output.verdict}", flush=True)
        save_manifest(platform)

    print_costs()
    save_manifest(platform)
    print(f"manifest: {manifest_path}", flush=True)

    # the tally the director reads first
    print("\n=== verdict tally by variant ===", flush=True)
    for style in styles:
        rows = [r for r in results if r["variant"] == style and r.get("verdict")]
        passed = sum(1 for r in rows if r["verdict"] == "PASS")
        total = sum(1 for _, st, _ in grid if st == style)
        pending = total - len(rows)
        print(f"{style:>10}: {passed}/{len(rows)} PASS"
              + (f", {pending} pending" if pending > 0 else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="generate on the Endpoint (default: dry run)")
    parser.add_argument("--resume", metavar="DIR",
                        help="resume a crashed run's directory (uses its frozen-plan.json, renders and manifest)")
    args = parser.parse_args()
    asyncio.run(main(live=args.live, resume_dir=args.resume))
