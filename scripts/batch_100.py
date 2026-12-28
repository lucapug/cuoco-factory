"""A batch of records through the dish stage: the Capstone Step, live.

The driver and its state machine are in pipeline/batch.py; this is the live
wiring — the planner, the Sana Endpoint, the pinned judge — and the commands:

    uv run python scripts/batch_100.py --records 041,053,095          # dry run: prompts, briefs, limits. Starts nothing
    uv run python scripts/batch_100.py --records 041,053,095 --live   # a run: plan, render wave, judge wave, retries
    uv run python scripts/batch_100.py --live --interrupt-after 9     # dies after 9 renders: the interruption
    uv run python scripts/batch_100.py --resume runs/<run_id>         # continues that run from its state

Without --records the batch is every record that has a component canon. Once
every dish is decided, the accepted records' lines are spoken in groups — one
spot Job per group of 25 lines, two Jobs at a time (--no-voice to stop at the
dish). What a run costs: one Endpoint session per render wave (about 0.17
USD: a cold start, then about 2 s an option), one voice Job per group of
lines (minutes of start-up, then seconds a line), and cents of planner and
judge calls. The limits are chosen before the launch and written in the state:

    --budget-usd 5.0  --deadline-min 240  --min-acceptance 0.9  --judge-concurrency 8

A limit stops the run by refusing new work; in-flight work finishes, and the
reason lands in summary.json as `outcome`.

At the end of an invocation the driver writes summary.json (the course's HW3
template: wall, cost, accepted, the resume proof) and one trace.json per
record, and uploads them with the accepted dishes to the bucket
(`cuoco/runs/<run_id>/`) unless --no-upload.
"""

import argparse
import asyncio
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import nebius_serverless as ns

from pipeline import gpu_tools, gpu_utils, settings
from pipeline.batch import Batch, Ops, hard_exit, load_rows, load_state, log, new_state, save_state, summary
from pipeline.canon import dish_prompt_for, tiers
from pipeline.judge import VerdictStore, dish_brief, image_judge_for
from pipeline.judge import ride_out_overloads
from pipeline.media import ImageGenerator
from pipeline.planner import make_planner, record_text, without_own_ingredients


def limits(args) -> dict:
    return {
        "budget_usd": args.budget_usd,
        "deadline_min": args.deadline_min,
        "options_per_batch": settings.DISH_OPTIONS,
        "max_dish_batches": settings.MAX_DISH_BATCHES,
        "min_acceptance": args.min_acceptance,
        "judge_concurrency": args.judge_concurrency,
        "voice": not args.no_voice,
        "voice_group_size": args.voice_group_size,
        "voice_parallel": args.voice_parallel,
    }


# --- what the driver needs from the platform and the models --------------------------------


def live_ops(state: dict, run_dir: Path) -> Ops:
    store = VerdictStore(run_dir / "verdicts.json",  # the run's verdicts, across its invocations
                         on_retry=lambda attempt, delay: log(
                             state, "judge_overloaded", attempt=attempt, wait_s=round(delay)))

    async def plan(record: dict) -> dict:
        planner = make_planner()
        call = await ride_out_overloads(lambda: planner.run(record_text(record)))
        usage = call.run.usage  # a property, not a method
        state["planner"]["calls"] += 1
        state["planner"]["tokens"][0] += usage.input_tokens
        state["planner"]["tokens"][1] += usage.output_tokens
        plan = call.run.output
        plan.negative_prompt = without_own_ingredients(record, plan.negative_prompt)
        return plan.model_dump()

    async def start_endpoint() -> dict:
        await asyncio.to_thread(gpu_tools.start_dish_endpoint)
        endpoint = gpu_tools.endpoints["sana"]
        return {"id": endpoint.id, "url": endpoint.url, "token": endpoint.token,
                "platform": gpu_tools.platforms.get("sana")}

    async def stop_endpoint() -> dict | None:
        """The Endpoint down and deleted, whatever it takes: its session is
        billed even if the stop fails half way. Deleted, not just stopped — so
        the next wave must CREATE again: the registry forgets the object it
        holds, or start_dish_endpoint restarts an id that no longer exists
        (NOT_FOUND — hit live on 2026-12-28, first multi-wave run)."""
        mark = len(gpu_utils.costs)
        try:
            await asyncio.to_thread(gpu_tools.stop_endpoints)
            await asyncio.to_thread(gpu_utils.delete_agent_endpoints)
        finally:
            if "sana" in gpu_tools.running_since:
                gpu_tools.record_cost("sana")
            gpu_tools.endpoints.pop("sana", None)  # the id is gone: a stale object would .start() into NOT_FOUND
        new = gpu_utils.costs[mark:]
        return new[0] if new else None

    def render(endpoint: dict, record: dict, plan: dict, batch_no: int, seed: int, media_dir: Path):
        negative_prompt = settings.DISH_NEGATIVE_PROMPT
        if plan["negative_prompt"].strip():
            negative_prompt += ", " + plan["negative_prompt"].strip()
        generator = ImageGenerator(
            endpoint["url"], settings.SANA_MODEL, token=endpoint["token"],
            size=settings.DISH_SIZE, steps=settings.DISH_STEPS, guidance=settings.DISH_GUIDANCE,
            negative_prompt=negative_prompt, out_dir=media_dir,
        )
        started = time.monotonic()
        path = generator.generate_image_tool(
            dish_prompt_for(record), prefix=f"{record['id']}_b{batch_no}_s{seed}", seed=seed)
        return path, round(time.monotonic() - started, 2)

    async def judge(record: dict, path: Path):
        agent = image_judge_for(record, tiers(record))
        return await store.judge(agent, path, brief=dish_brief(record, tiers(record)),
                                 model=settings.JUDGE_MODEL)

    def orphan_endpoint() -> list[str]:
        """What a crash left: every agent- Endpoint is deleted, running or not."""
        before = gpu_utils.agent_endpoints()
        gpu_utils.delete_agent_endpoints()
        return [endpoint_id for endpoint_id, _ in before]

    # -- the voice wave: a group of lines in one spot Job

    def submit_group(records: list[dict], group_no: int) -> dict:
        """One Job for the group: the TTS script, the request with its lines and
        the voice reference go in; inside, the model is loaded once for all."""
        remote = f"cuoco/runs/{state['run_id']}/voice/g{group_no}"
        ref_remote = f"cuoco/voice/references/{settings.VOICE_REFERENCE.name}"
        request = run_dir / "voice" / f"g{group_no}-request.json"
        request.parent.mkdir(parents=True, exist_ok=True)
        request.write_text(json.dumps({
            "model": settings.VOICE_MODEL,
            "lines": [{"id": record["id"], "text": record["voice_line"]} for record in records],
            "reference": f"/data/{ref_remote}",
            "exaggeration": settings.VOICE_EXAGGERATION,
            "out": f"/data/{remote}",
        }))
        gpu_utils.s3("cp", str(settings.VOICE_REFERENCE), f"s3://{settings.BUCKET}/{ref_remote}")
        # the Job name is lowercase digits and hyphens only: 2-37 characters
        name = f"voice-{state['run_id'].lower()}-g{group_no}"[:37]
        job = ns.Job(
            name=name,
            image=settings.WORKER_IMAGE,
            command=["python", "/job/openweights_tts.py", "/job/request.json"],
            gpu="h100",
            pricing="spot",
            timeout="1h",
            disk="500Gi",
            volumes=[f"s3://{settings.BUCKET}:/data"],
            env={"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {},
            inject_files=[
                f"{(gpu_tools.JOBS_DIR / 'openweights_tts.py').resolve()}:/job/openweights_tts.py",
                f"{request.resolve()}:/job/request.json",
            ],
        ).create()
        print(f"voice Job {job.id} ({name}): {len(records)} lines", flush=True)
        return {"job_id": job.id, "started_at": datetime.now(timezone.utc).isoformat(), "remote": remote}

    async def submit_voices(records: list[dict], group_no: int) -> dict:
        return await asyncio.to_thread(submit_group, records, group_no)

    async def wait_voices(job: dict) -> dict:
        """Until the Job is in a state it won't leave. A Job bills from its
        creation to its end, whatever that end is. The state probe is a CLI call
        run from a process full of SDK threads, and it can die silently (empty
        stderr, the fork of a threaded process) — transient, so it is retried
        with a growing wait, never trusted as the Job's end."""
        polls, delay = 0, 15
        while True:
            try:
                current = await asyncio.to_thread(gpu_utils.job_state, job["job_id"])
                polls = 0
            except Exception:
                polls += 1
                if polls >= 5:
                    raise
                print(f"voice state probe failed ({polls}/5), retrying in {delay} s", flush=True)
                await asyncio.sleep(delay)
                delay = min(delay * 2, 120)
                continue
            if current in gpu_utils.FINAL or current == "DELETED":
                break
            await asyncio.sleep(20)
        seconds = (datetime.now(timezone.utc) - datetime.fromisoformat(job["started_at"])).total_seconds()
        usd = None if current == "DELETED" else seconds * gpu_tools.JOB_PRICE / 3600
        if usd is not None:
            try:
                platform = await asyncio.to_thread(gpu_tools.gpu_platform, "job", job["job_id"])
            except RuntimeError:
                platform = "?"
            gpu_utils.add_cost(f"voice job {job['job_id'][-6:]} [{platform}]", seconds, gpu_tools.JOB_PRICE)
        print(f"voice Job {job['job_id'][-6:]}: {current} after {seconds / 60:.1f} min", flush=True)
        return {"state": current, "seconds": seconds, "usd_per_hour": gpu_tools.JOB_PRICE, "usd": usd}

    async def fetch_voices(job: dict, records: list[dict]) -> dict:
        """The finished lines out of the bucket, next to their dishes. A line
        the Job didn't write comes back as None."""
        async def one(record: dict):
            local = run_dir / record["id"] / "media" / "voice.wav"
            local.parent.mkdir(parents=True, exist_ok=True)
            try:
                await asyncio.to_thread(
                    gpu_utils.s3, "cp",
                    f"s3://{settings.BUCKET}/{job['remote']}/{record['id']}-trim.wav", str(local))
            except Exception:  # no such object: the line was never written
                local.unlink(missing_ok=True)
                return record["id"], None
            return record["id"], str(local)

        return dict(await asyncio.gather(*(one(record) for record in records)))

    return Ops(plan, start_endpoint, stop_endpoint, render, judge, orphan_endpoint,
               crash=hard_exit, submit_voices=submit_voices, wait_voices=wait_voices,
               fetch_voices=fetch_voices)


def upload(run_dir: Path, state: dict) -> int:
    """The evidence to the bucket: the state, the summary, every record's trace
    and its accepted dish. Options that didn't pass stay local."""
    remote = f"s3://{settings.BUCKET}/cuoco/runs/{state['run_id']}/"
    files = [run_dir / "state.json", run_dir / "summary.json"]
    for rid, record in state["records"].items():
        if record["passed"]:
            files += [run_dir / rid / "trace.json", run_dir / record["passed"]["path"]]
        if record.get("voice"):
            files.append(run_dir / record["voice"]["path"])
    for path in files:
        gpu_utils.s3("cp", str(path), f"{remote}{path.relative_to(run_dir)}")
    print(f"uploaded {len(files)} files to {remote}", flush=True)
    return len(files)


# --- what a run says about itself -----------------------------------------------------------


def dry_run(state: dict, rows: dict[str, dict]) -> None:
    limits_ = state["limits"]
    print(f"DRY RUN: {len(rows)} records, nothing started, no cost.")
    print(f"limits: budget {limits_['budget_usd']} USD, deadline {limits_['deadline_min']} min, "
          f"at most {limits_['max_dish_batches']} batches of {limits_['options_per_batch']} options, "
          f"min acceptance {limits_["min_acceptance"]:.0%}, {limits_['judge_concurrency']} judges in parallel")
    print(f"negatives: {settings.DISH_NEGATIVE_PROMPT} + the planner's per-record confusions (written at run time)")
    print(f"judge: {settings.JUDGE_MODEL}")
    for rid, row in rows.items():
        print(f"\n=== {rid} {row['recipe']} ({row['region']}, {row['course']})")
        print(f"dish prompt: {dish_prompt_for(row)}")
        print(f"brief:\n{dish_brief(row, tiers(row))}")
    options = len(rows) * limits_["options_per_batch"]
    print(f"\nestimate: one render wave of {options} options is about "
          f"{options * 2 / 60:.0f} min on a warm Endpoint plus a cold start (about 0.17 USD at "
          f"{state['prices']['usd_per_hour']} USD/h); retries add waves.")


def resume_plan(state: dict) -> None:
    """What a resume would continue from — and the one thing it must be told
    to do, not just shown: an Endpoint a crash left running keeps billing
    until a live resume closes it."""
    stages = {}
    for record in state["records"].values():
        stages[record["stage"]] = stages.get(record["stage"], 0) + 1
    options = sum(len(r["options"]) for r in state["records"].values())
    verdicts = sum(len(r["judged"]) for r in state["records"].values())
    print(f"DRY RUN of the resume of {state['run_id']}: nothing started.")
    print(f"records by stage: {stages} · {options} options on record, {verdicts} verdicts")
    if state["outcome"]:
        print(f"outcome so far: {state['outcome']}")
    if state["open_session"]:
        print(f"\nWARNING: the last invocation died with an Endpoint up "
              f"({state['open_session'].get('endpoint_id')}). It bills until a LIVE resume "
              f"closes it: rerun with --live.")


def report(run_dir: Path, state: dict) -> None:
    s = summary(state, run_dir)
    print(f"\n=== {state['run_id']}: {s['outcome']}")
    print(f"accepted {s['accepted_illustrations']}/{s['records']} at the first batch: {s['first_pass_records']}"
          f" · rendered {s['rendered_illustrations']} · judged {s['reviewed_illustrations']}")
    print(f"voiced {s['voiced_records']} of {s['accepted_illustrations']} accepted records "
          f"in {s['voice_jobs']} voice Jobs ({s['voice_usd']} USD)")
    print(f"cost {s['total_cost_usd']} USD (GPU {s['gpu_usd']}, models {s['llm_usd']}) · per accepted asset "
          f"{s['cost_per_accepted_asset_usd']} USD · wall {s['actual_wall_min']} min")
    print(f"service time per accepted asset: p50 {s['p50_service_s_per_asset']} s, p95 {s['p95_service_s_per_asset']} s"
          f" · judge p50 {s['judge']['p50_ms']} ms, p95 {s['judge']['p95_ms']} ms")
    print(f"judge: {s['judge']['calls']} calls, {s['judge']['overloads']} overloads ridden out "
          f"({s['judge']['waited_s']} s), peak {s['judge']['peak_parallel']} in parallel")
    if s["interruptions"]:
        print(f"resume proof: {len(s['completed_before_interruption'])} options recorded before the "
              f"interruption, {len(s['generated_on_resume'])} rendered after, "
              f"{len(s['options_adopted_on_resume'])} adopted from disk · regenerated {s['regenerated_count']} · "
              f"fingerprints changed {s['changed_fingerprints']} · verdict cache hits "
              f"{s['verdict_cache_hits_since_resume']}")
    print(f"summary: {run_dir / 'summary.json'}")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--records", help="comma-separated record ids (default: every record with a canon)")
    parser.add_argument("--live", action="store_true", help="run for real (default: dry run)")
    parser.add_argument("--resume", metavar="DIR", help="continue the run in this directory")
    parser.add_argument("--interrupt-after", type=int, metavar="N",
                        help="die after N renders of this invocation, as a crash would: the interruption")
    parser.add_argument("--budget-usd", type=float, default=5.0)
    parser.add_argument("--deadline-min", type=float, default=240.0)
    parser.add_argument("--steps", type=int, default=None,
                        help="override the pinned dish sampling steps (default: settings.DISH_STEPS)")
    parser.add_argument("--guidance", type=float, default=None,
                        help="override the pinned dish guidance scale (default: settings.DISH_GUIDANCE)")
    parser.add_argument("--style-prefix", default=None,
                        help="override the pinned dish style prefix (default: settings.STYLE_PREFIX)")
    parser.add_argument("--min-acceptance", type=float, default=0.9,
                        help="below this share of accepted records the outcome is acceptance_rate_below_minimum")
    parser.add_argument("--judge-concurrency", type=int, default=8)
    parser.add_argument("--no-upload", action="store_true", help="keep the evidence local")
    parser.add_argument("--no-voice", action="store_true",
                        help="stop at the accepted dish: don't speak the lines")
    parser.add_argument("--voice-group-size", type=int, default=25,
                        help="lines per voice Job: one model load for the whole group")
    parser.add_argument("--voice-parallel", type=int, default=2, help="voice Jobs at a time")
    parser.add_argument("--mlflow", action="store_true",
                        help="trace every model call live into a local MLflow server (http://127.0.0.1:5050, store runs/mlflow/)")
    args = parser.parse_args(argv)

    if args.steps is not None or args.guidance is not None or args.style_prefix is not None:
        if args.resume:
            raise SystemExit("pin overrides (--steps/--guidance/--style-prefix) are a new-run decision: a resume honours the recorded pins")
        settings.DISH_STEPS = args.steps if args.steps is not None else settings.DISH_STEPS
        settings.DISH_GUIDANCE = args.guidance if args.guidance is not None else settings.DISH_GUIDANCE
        if args.style_prefix is not None:
            settings.STYLE_PREFIX = args.style_prefix
        print(f"pin override: steps={settings.DISH_STEPS} guidance={settings.DISH_GUIDANCE} "
              f"style_prefix={settings.STYLE_PREFIX[:60]}...", flush=True)

    if args.resume:
        run_dir = Path(args.resume)
        state = load_state(run_dir)
        rows = load_rows(list(state["records"]))
    else:
        rows = load_rows(args.records.split(",") if args.records else None)
        state = new_state(f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-batch", rows, limits(args))
        run_dir = settings.RUNS_DIR / state["run_id"]
    if not args.live:
        if args.resume:
            resume_plan(state)
        else:
            dry_run(state, rows)
        return

    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    if args.mlflow:
        import mlflow

        mlflow.set_tracking_uri("http://127.0.0.1:5050")  # 5000 is AirPlay on this Mac (2026-12-26)
        mlflow.set_experiment("cuoco-factory")
        # Every model call (planner, judge) becomes a span with its messages and tokens,
        # written live while the run works — the dashboard the rubric's observability
        # row asks for. silent=True hides the integration's per-call deprecation warnings.
        mlflow.pydantic_ai.autolog(silent=True)
        mlflow.set_tags({"mlflow.runName": state["run_id"], "judge_model": settings.JUDGE_MODEL,
                         "min_acceptance": state["limits"]["min_acceptance"],
                         "budget_usd": args.budget_usd})
        print(f"MLflow live tracing on http://127.0.0.1:5050 (experiment cuoco-factory, run {state['run_id']})", flush=True)
    gpu_tools.refresh_prices()
    state["prices"] = dict(gpu_tools.PRICES)
    if args.resume:
        save_state(run_dir, state)
    batch = Batch(state, run_dir, rows, live_ops(state, run_dir), interrupt_after=args.interrupt_after)
    asyncio.run(batch.run(resume=bool(args.resume)))
    report(run_dir, state)
    if not args.no_upload and state["outcome"] not in ("", "judge_unavailable"):
        upload(run_dir, state)


if __name__ == "__main__":
    main()
