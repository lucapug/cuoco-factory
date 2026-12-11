"""Skeleton 041: one recipe, vertical, from the CSV to dish + voice.

The first per-recipe run of the Il Cuoco factory, on recipe 041 (torta della
nonna): the agent plans the prompts, starts its own Sana endpoint, renders the
dish as options (one prompt, several seeds), has them judged, and only after
a PASS does it voice the record's line as a spot Job — the Module 2 patterns
on the capstone's data.

    .venv/bin/python -m pipeline.run_041           # dry: prompts and plan, no cost
    .venv/bin/python -m pipeline.run_041 --live    # real GPUs (a few cents)

Whatever happens to the agent, the finally block stops the Endpoints and
cancels unfinished Jobs; the trace records the costs and goes to the bucket.
"""

import argparse
import asyncio
import csv
import time
from datetime import datetime, timezone
from pathlib import Path

from pipeline.agent import media_agent
from pipeline.agent_utils import NamedCallback
from pipeline.gpu_tools import jobs, stop_endpoints
from pipeline.gpu_utils import delete_agent_endpoints, delete_unfinished_jobs, print_costs
from pipeline.recipe_card import Card
from pipeline.settings import ROOT, require_env
from pipeline.trace import save_trace

RECIPE_ID = "041"


def load_record(recipe_id: str) -> dict:
    with open(ROOT / "data" / "recipes_100.csv", newline="") as f:
        for row in csv.DictReader(f):
            if row["id"] == recipe_id:
                return row
    raise ValueError(f"recipe {recipe_id} not found in data/recipes_100.csv")


async def main(live: bool) -> None:
    record = load_record(RECIPE_ID)
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    media_dir = ROOT / "pipeline" / "runs" / run_id / "media"
    card = Card(record=record, run_id=run_id, media_dir=media_dir)
    print(f"record {record['id']}: {record['recipe']} ({record['region']}, {record['course']})")
    print(f"voice line: {record['voice_line']}")
    print(f"run_id: {run_id}\n")

    if not live:
        print("Dry run: nothing started, no cost.")
        print("Live would do: plan_recipe -> start_dish_endpoint -> generate_dish (a batch")
        print("of options) -> review_dish -> (up to two retry batches) -> generate_voice")
        print("-> trace to bucket.")
        return

    require_env("NEBIUS_API_KEY", "BUCKET")
    start = time.monotonic()
    try:
        result = await media_agent.run(
            f"Make the media assets for recipe {record['id']} ({record['recipe']}).",
            deps=card,
            event_stream_handler=NamedCallback(media_agent),
        )
    finally:
        stop_endpoints()  # whatever happens to the agent, our code stops its Endpoints
        delete_unfinished_jobs([job.id for job in jobs])  # no Job of this run keeps running
        delete_agent_endpoints()  # the stopped Endpoint stays otherwise; delete it too
    print(f"\nTook {time.monotonic() - start:.0f} s")
    print("The agent's answer:\n", result.output)

    trace_path = save_trace(card, run_id, usage=result.usage, agent_output=result.output)
    print_costs()
    print(f"trace: {trace_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--live", action="store_true", help="start real GPUs and Jobs")
    asyncio.run(main(parser.parse_args().live))
