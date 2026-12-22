"""Prompt tuning for recipe 041's dish, with a fixed seed and one warm endpoint.

Kept as the record of its run of 2026-12-09 (runs/20261209T154426Z-tune/),
not as a tool: the planner wrote the dish prompt then. Since 2026-12-21 the
dish prompt is the record's component canon (pipeline/canon.py) and
`PlannerPlan` has no `dish_prompt`, so this script does not run as it is.

Iterating the prompt through the full agent pays the cold start per batch;
here one endpoint stays warm for the whole session, each variant costs cents,
and the SAME seed (7) makes the differences come from the prompt alone.

The baseline variant is the planner's own prompt; the tuned variants encode
the judge's fixes from the first runs (baked golden shortcrust top, slim ivory
pine nuts studded into the crust, dry matte icing-sugar dust). Every image
goes to the same pinned judge with the same brief.

    uv run python scripts/tune_dish_041.py
"""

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
from pipeline.recipe_card import Card
from pipeline.settings import ROOT, RUNS_DIR

# Fixed negatives for ALL variants, so the prompt differences stay isolated:
# the series rules + this dish's known confusions (judge feedback, run 3-4).
EXTRA_NEGATIVES = "white frosting, glaze, glossy icing"

VARIANTS = {
    "v1_planner": None,  # filled below with the planner's own prompt
    "v2_baked_top": (
        "warm hand-painted 2d storybook illustration, soft gouache textures, gentle dark "
        "outlines, muted terracotta olive and cream palette, flat illustrated look, "
        "not photographic. A single wedge slice of torta della nonna on a round cream "
        "ceramic plate, cut side facing the viewer. An evenly browned, matte, biscuit-like "
        "baked shortcrust pastry lid covers the entire top of the slice; over the golden "
        "crust lies a thin dry veil of white icing sugar, sifted like flour, so the golden "
        "pastry colour shows through everywhere. Small, slim, pale-ivory pine nuts are "
        "studded into the browned crust, a dozen of them, tips lightly toasted. The cut face "
        "reveals a thick pale-golden vanilla custard layer over a firm baked pastry base. "
        "Warm morning light, clean uncluttered background, a rustic wooden table."
    ),
    "v3_powdery": (
        "warm hand-painted 2d storybook illustration, soft gouache textures, gentle dark "
        "outlines, muted terracotta olive and cream palette, flat illustrated look, "
        "not photographic. A wedge slice of torta della nonna, the Italian grandmother's "
        "custard tart, on a cream ceramic plate. Its domed lid is golden-brown baked "
        "shortcrust pastry, dry and biscuity, and a snowfall of fine white icing-sugar "
        "powder rests on it as a light matte dusting, like flour sifted through a sieve: "
        "the sugar lies as dry white powder, some of it drifted onto the plate. Slim ivory "
        "pine nuts, each like a tiny elongated grain, peek out of the powdery crust. "
        "The cross-section shows silky golden custard between two layers of baked pastry. "
        "Gentle Tuscan afternoon light, rustic wooden table, storybook still life."
    ),
    "v4_short": (
        "warm hand-painted 2d storybook illustration, soft gouache textures, flat illustrated "
        "look. A wedge of torta della nonna on a cream plate: golden-brown baked pastry lid, "
        "a light dusting of white icing sugar as dry powder, slim ivory pine nuts on the "
        "crust, golden custard layer in the cut side. Rustic wooden table, warm light."
    ),
}


def record() -> dict:
    import csv

    with open(ROOT / "data" / "recipes_100.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["id"] == "041":
                return row
    raise ValueError("recipe 041 not found")


async def main() -> None:
    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    rec = record()
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-tune"
    out = RUNS_DIR / run_id / "media"
    out.mkdir(parents=True, exist_ok=True)
    print(f"run_id: {run_id}")

    # the planner writes the baseline prompt AND the recipe-specific negatives
    plan = (await make_planner().run(
        f"recipe: {rec['recipe']}\nregion: {rec['region']}\ncourse: {rec['course']}\n"
        f"key ingredients: {rec['key_ingredients']}\nplating: {rec['plating']}\n"
        f"served: {rec['hot']}\nvoice line (not yours to change): {rec['voice_line']}"
    )).output
    VARIANTS["v1_planner"] = plan.dish_prompt
    negatives = f"{settings.DISH_NEGATIVE_PROMPT}, {plan.negative_prompt.strip()}, {EXTRA_NEGATIVES}"
    print(f"negatives: {negatives}\n")

    start = time.monotonic()
    try:
        await asyncio.to_thread(start_dish_endpoint)  # one warm endpoint for all variants
        platform = gpu_platform("endpoint", endpoints["sana"].id)
        print(f"endpoint platform: {platform}")

        generator = ImageGenerator(
            endpoints["sana"].url,
            settings.SANA_MODEL,
            token=endpoints["sana"].token,
            size=settings.DISH_SIZE,
            seed=settings.DISH_SEED,
            steps=settings.DISH_STEPS,
            guidance=settings.DISH_GUIDANCE,
            negative_prompt=negatives,
            out_dir=out,
        )

        results = []
        for name, prompt in VARIANTS.items():
            t0 = time.monotonic()
            path = generator.generate_image_tool(prompt, prefix=name)
            run = await judge(image_judge_for(rec), Path(path))
            results.append(
                {
                    "variant": name,
                    "prompt": prompt,
                    "path": path,
                    "verdict": run.output.verdict,
                    "problems": run.output.problems,
                    "fix": run.output.fix,
                    "gen_s": round(time.monotonic() - t0, 1),
                }
            )
            print(f"{name}: {run.output.verdict} ({results[-1]['gen_s']} s render)")
            for problem in run.output.problems:
                print(f"    - {problem}")
    finally:
        stop_endpoints()
        delete_agent_endpoints()

    # record_cost in stop_endpoints already bills the warm session once
    print_costs()

    summary = {
        "run_id": run_id,
        "seed": settings.DISH_SEED,
        "negative_prompt": negatives,
        "endpoint_platform": platform,
        "judge_model": settings.JUDGE_MODEL,
        "variants": results,
    }
    (out.parent / "tune.json").write_text(json.dumps(summary, indent=2))
    print(f"summary: {out.parent / 'tune.json'}")


if __name__ == "__main__":
    asyncio.run(main())
