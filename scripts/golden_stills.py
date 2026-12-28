"""Dish stills for the golden set: the same renderer as the run, seeds the run never draws.

The golden set measures the judge, so its images must look like the run's and
must not be the run's: each record is rendered at the production pin
(size, steps, guidance, style prefix, scene suffix) with seeds from 1001 up,
while the run draws from settings.DISH_SEED (7) in batches. Nothing here is
judged or voiced: the labels are the director's, written before any verdict.

One difference from the run is declared: these stills carry only the global
negative prompt (settings.DISH_NEGATIVE_PROMPT). The run's recipe-specific
negatives are written by the planner at run time, so they don't exist yet.

    uv run python scripts/golden_stills.py                      # dry run: records and prompts. Starts nothing
    uv run python scripts/golden_stills.py --live               # one warm endpoint, every still
    uv run python scripts/golden_stills.py --records 001,064 --seeds 1001 --live
"""

import argparse
import asyncio
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from pipeline import gpu_tools, gpu_utils, settings
from pipeline import settings as s
from pipeline.canon import dish_prompt_for, tiers
from pipeline.gpu_utils import delete_agent_endpoints, print_costs
from pipeline.media import ImageGenerator

# Seven courses between them, none of the three recipes the existing pool is made of.
DEFAULT_RECORDS = "001,004,009,027,047,064,077"
DEFAULT_SEEDS = "1001,1002,1003"


def rows(ids: list[str]) -> dict[str, dict]:
    with open(s.ROOT / "data" / "recipes_100.csv", newline="") as f:
        wanted = set(ids)
        return {r["id"]: r for r in csv.DictReader(f) if r["id"] in wanted}


async def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--records", default=DEFAULT_RECORDS)
    parser.add_argument("--seeds", default=DEFAULT_SEEDS, help="comma-separated; keep them away from the run's seed family")
    parser.add_argument("--live", action="store_true", help="render for real (default: dry run)")
    args = parser.parse_args(argv)

    ids, seeds = args.records.split(","), [int(x) for x in args.seeds.split(",")]
    if any(seed < 1000 for seed in seeds):
        raise SystemExit("seeds under 1000 are the run's family: the golden set stays out of it")
    records = rows(ids)
    missing = sorted(set(ids) - set(records))
    if missing:
        raise SystemExit("records not in recipes_100.csv: " + ", ".join(missing))
    for rid, record in records.items():
        prompt = dish_prompt_for(record)  # raises CanonError where there is no canon
        print(f"--- {rid} {record['recipe']}\n{prompt}\nbrief tiers: {tiers(record)}")
    print(f"pin: {s.DISH_SIZE} steps={s.DISH_STEPS} guidance={s.DISH_GUIDANCE} model={s.SANA_MODEL}@{s.SANA_REVISION[:7]}")
    print(f"negatives: {s.DISH_NEGATIVE_PROMPT}\n{len(records) * len(seeds)} stills: {len(records)} records x seeds {seeds}")
    if not args.live:
        print("\ndry run: nothing started. --live renders them.")
        return

    settings.require_env("NEBIUS_API_KEY")
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-golden-stills"
    media = s.RUNS_DIR / run_id / "media"
    media.mkdir(parents=True, exist_ok=True)
    stills = []
    try:
        await asyncio.to_thread(gpu_tools.start_dish_endpoint)
        endpoint = gpu_tools.endpoints["sana"]
        print(f"endpoint ready ({gpu_tools.platforms.get('sana')}): {endpoint.id}", flush=True)
        generator = ImageGenerator(
            endpoint.url, s.SANA_MODEL, token=endpoint.token, size=s.DISH_SIZE,
            steps=s.DISH_STEPS, guidance=s.DISH_GUIDANCE,
            negative_prompt=s.DISH_NEGATIVE_PROMPT, out_dir=media,
        )
        for seed in seeds:
            for rid, record in records.items():
                started = time.monotonic()
                path = Path(generator.generate_image_tool(
                    dish_prompt_for(record), prefix=f"{rid}_g_s{seed}", seed=seed))
                still = {"record": rid, "recipe": record["recipe"], "seed": seed,
                         "path": path.name, "gen_s": round(time.monotonic() - started, 2)}
                stills.append(still)
                print(f"{rid} s{seed}: {still['gen_s']} s", flush=True)
    finally:
        gpu_tools.stop_endpoints()
        delete_agent_endpoints()
        print_costs()

    (media.parent / "summary.json").write_text(json.dumps({
        "run_id": run_id, "purpose": "golden set stills, never in the run: seeds from 1001",
        "pin": {"size": s.DISH_SIZE, "steps": s.DISH_STEPS, "guidance": s.DISH_GUIDANCE,
                "model": s.SANA_MODEL, "revision": s.SANA_REVISION},
        "negative_prompt": s.DISH_NEGATIVE_PROMPT,
        "platform": gpu_tools.platforms.get("sana"), "gpu_costs": gpu_utils.costs,
        "prompts": {rid: dish_prompt_for(r) for rid, r in records.items()},
        "stills": stills,
    }, indent=1))
    print(f"summary: {media.parent / 'summary.json'}")


if __name__ == "__main__":
    asyncio.run(main())
