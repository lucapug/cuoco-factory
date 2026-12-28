"""The batch driver: many records through the dish stage, on one state file.

The Capstone Step (course Module 3; HW3's state machine at the scale of the
record): a batch of records that survives an interruption and resumes without
paying twice for anything. Every record walks the same stages:

    pending --> planned --> rendered --> accepted --> voiced
                                  |          |
                                  |          +-> exhausted (no PASS in its last batch)
                                  +-> planned again (no PASS: the next batch, new seeds)

The driver works in waves, never record by record:

- PLAN. The planner writes every record's plan once; from then on the plan is
  frozen in the state (the planner is not deterministic, and a plan rewritten
  after a crash would change what a resume renders).
- RENDER. Every record that needs a batch is rendered on ONE warm Endpoint,
  then the Endpoint stops. Each option is saved to the state as soon as its
  file is on disk, with its fingerprint.
- JUDGE. Options are judged with several records in parallel, each record in
  seed order, stopping at its first PASS. No GPU bills while the judge
  thinks, and a verdict is never bought twice (VerdictStore).
- VOICE. The accepted records' lines are spoken in groups — one Job per
  group, a few Jobs at a time — once the dishes are done. A voice Job costs
  what it costs to start (venv, install, model load: minutes), not what its
  lines cost (seconds each), so one line or twenty-five in a Job come at the
  same price: a group is where the money is saved, where parallel judges
  save the time (director's rule of 2026-12-21).

An interruption is any death of the process. The resume reads the state,
closes what the crash left behind (an Endpoint still billing, an option on
disk that never got saved), and continues: a recorded option is never rendered
again, a judged option is never judged again. `summary()` measures whether
that held.

Everything that touches the platform or a model is injected (`Ops`), so the
state machine runs offline against fakes in the tests. `scripts/batch_100.py`
is the live wiring.
"""

import asyncio
import csv
import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Awaitable, Callable

from pipeline import gpu_tools, settings
from pipeline.canon import CanonError, canon_for, dish_prompt_for, tiers
from pipeline.judge import Judgement, Review
from pipeline.media import file_sha256, png_opens
from pipeline.planner import PlannerPlan
from pipeline.recipe_card import Card, Dish
from pipeline.trace import build_trace

STAGES = ("pending", "planned", "rendered", "accepted", "exhausted", "voiced")
TERMINAL = ("accepted", "exhausted")  # the dish is decided
DISH_DONE = ("accepted", "voiced")  # the dish passed
# A soft outcome: the run stopped short and a resume clears it. Every other
# outcome is final for the run.
SOFT_OUTCOMES = ("judge_unavailable", "voice_incomplete")
VOICE_TRIES = 2  # Jobs a line may cost before it is left unspoken
CIRCUIT_BREAKER = 2  # records whose judge gave up, in one wave, before the wave stops
PLAN_CONCURRENCY = 4


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ago(iso: str) -> float:
    """Seconds since a timestamp of now()."""
    return (datetime.now(timezone.utc) - datetime.fromisoformat(iso)).total_seconds()


def hard_exit() -> None:
    """What an interruption is: the process dies here, no cleanup runs."""
    os._exit(3)


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def llm_cost(tokens_in: int, tokens_out: int) -> float:
    """What model calls cost, at the course's estimate (settings.LLM_PRICE_PER_M)."""
    price_in, price_out = settings.LLM_PRICE_PER_M
    return (tokens_in * price_in + tokens_out * price_out) / 1e6


@dataclass
class Ops:
    """What the driver needs from the outside. The tests answer with fakes."""

    plan: Callable[[dict], Awaitable[dict]]  # record -> its plan
    start_endpoint: Callable[[], Awaitable[dict]]  # -> {id, url, token, platform}
    stop_endpoint: Callable[[], Awaitable[dict | None]]  # -> the closed session's cost entry
    render: Callable  # (endpoint, record, plan, batch, seed, media_dir) -> (path, gen_s)
    judge: Callable[[dict, Path], Awaitable[Judgement]]  # (record, image) -> verdict
    orphan_endpoint: Callable[[], list[str]]  # closes what a crash left; -> the ids that were there
    crash: Callable[[], None] = hard_exit
    # the voice wave (optional: a driver without these never speaks)
    submit_voices: Callable | None = None  # async (records, group_no) -> {job_id, started_at, ...}
    wait_voices: Callable | None = None  # async (job) -> {state, seconds, usd_per_hour, usd}
    fetch_voices: Callable | None = None  # async (job, records) -> {record id: local wav path | None}


# --- the state file -----------------------------------------------------------------------


def new_state(run_id: str, rows: dict[str, dict], limits: dict) -> dict:
    """A run before its first wave. Every pin a resume must honour is in it."""
    return {
        "schema_version": 1,
        "run_id": run_id,
        "created_at": now(),
        "updated_at": None,
        "prices": dict(gpu_tools.PRICES),
        "config": {
            "model": settings.SANA_MODEL,
            "revision": settings.SANA_REVISION,
            "size": settings.DISH_SIZE,
            "steps": settings.DISH_STEPS,
            "guidance": settings.DISH_GUIDANCE,
            "options": settings.DISH_OPTIONS,
            "style_prefix": settings.STYLE_PREFIX,
            "scene_suffix": settings.SCENE_SUFFIX,
            "negative_prompt": settings.DISH_NEGATIVE_PROMPT,
            "judge_model": settings.JUDGE_MODEL,
        },
        "limits": limits,
        "records": {
            rid: {
                "stage": "pending",
                "plan": None,
                "options": [],  # {batch, seed, path, sha256, gen_s, rendered_at, adopted}
                "judged": [],  # {seed, verdict, problems, fix, garnish_notes, judge_ms, cached, at}
                "passed": None,  # {seed, path} of the first PASS
                "first_rendered_at": None,
                "accepted_at": None,
                "voice": None,  # {path, job} of the spoken line, once it is home
                "voice_tries": 0,  # voice Jobs this line was submitted to
            }
            for rid in rows
        },
        "gpu_sessions": [],  # every Endpoint session and voice Job, closed ones only
        "voice_jobs": [],  # one entry per voice Job: the receipt, then its result
        "open_session": None,  # set while an Endpoint is (or may be) billing
        "judge": {"calls": 0, "hits": 0, "overloads": 0, "waited_s": 0.0, "tokens": [0, 0], "peak_parallel": 0},
        "planner": {"calls": 0, "tokens": [0, 0]},
        "renders": [],  # every render call: {at, record, seed, batch}
        "resumes": [],  # {at, recorded, adopted, judge_hits_before}
        "outcome": "",
        "first_submit_at": None,
        "finished_at": None,
        "events": [],
    }


def load_state(run_dir: Path) -> dict:
    return json.loads((run_dir / "state.json").read_text())


def save_state(run_dir: Path, state: dict) -> None:
    """The state to its file, whole: a crash leaves either the old or the new one."""
    state["updated_at"] = now()
    path = run_dir / "state.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=1))
    temporary.replace(path)


def log(state: dict, event: str, **detail) -> None:
    state["events"].append({"at": now(), "event": event, **detail})
    print(f"{event} {json.dumps(detail, default=str)}", flush=True)


def load_rows(ids: list[str] | None = None) -> dict[str, dict]:
    """The records of data/recipes_100.csv by id — only those with a component
    canon: a record without one has no dish prompt to render."""
    with open(settings.ROOT / "data" / "recipes_100.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    if ids is not None:
        wanted = set(ids)
        missing = wanted - {row["id"] for row in rows}
        if missing:
            raise SystemExit(f"records not in the records file: {sorted(missing)}")
        rows = [row for row in rows if row["id"] in wanted]
    ready, not_ready = {}, {}
    for row in rows:
        try:
            canon_for(row)
        except CanonError as error:
            not_ready[row["id"]] = str(error)
            continue
        ready[row["id"]] = row
    if not ready:
        raise SystemExit("no record has a component canon yet (scripts/canon.py)")
    if ids is not None and not_ready:
        raise SystemExit("records without a component canon (scripts/canon.py): " + ", ".join(sorted(not_ready)))
    for rid, error in sorted(not_ready.items()):
        print(f"skipping {rid}: {error}")
    return ready


# --- the driver --------------------------------------------------------------------------


class Batch:
    """One invocation of the driver on one run directory. A resume is a new
    Batch on the state the last one left."""

    def __init__(self, state: dict, run_dir: Path, rows: dict[str, dict], ops: Ops, *,
                 interrupt_after: int | None = None):
        self.state, self.run_dir, self.rows, self.ops = state, run_dir, rows, ops
        self.interrupt_after = interrupt_after  # after this many renders of THIS invocation, die
        self.rendered_now = 0
        self.judging = 0  # judge calls in flight
        self.voice = bool(state["limits"].get("voice")) and ops.submit_voices is not None
        self.state.setdefault("voice_jobs", [])

    async def run(self, resume: bool = False) -> dict:
        self.claim(resume)
        if resume:
            await self.reconcile()
        else:
            save_state(self.run_dir, self.state)
        try:
            await self.loop()
        except BaseException:
            if not self.state["outcome"]:
                self.state["outcome"] = "controller_error"
            self.finish()
            raise
        self.finish()
        return self.state

    def claim(self, resume: bool) -> None:
        """One driver per run directory: two would render the same options twice."""
        if not resume:
            if (self.run_dir / "state.json").exists():
                raise SystemExit(f"{self.run_dir} is a run already: resume it with --resume, or choose another run id")
            self.run_dir.mkdir(parents=True, exist_ok=True)
        claim = self.run_dir / "CLAIM"
        if claim.exists():
            pid = json.loads(claim.read_text()).get("pid")
            if pid and pid != os.getpid() and alive(pid):
                raise SystemExit(f"another driver (pid {pid}) is running on {self.run_dir}")
        claim.write_text(json.dumps({"pid": os.getpid(), "at": now()}))

    # -- what a crash left behind

    async def reconcile(self) -> None:
        recorded = [f"{rid} s{o['seed']}" for rid, r in self.state["records"].items() for o in r["options"]]
        resume = {  # where this resume starts from: counted, not timed
            "at": now(),
            "recorded": recorded,
            "renders": len(self.state["renders"]),
            "adopted": [],
            "judge_hits_before": self.state["judge"]["hits"],
        }
        if self.state["outcome"] in SOFT_OUTCOMES:
            self.state["outcome"] = ""
        if self.state["open_session"]:
            # The driver died with an Endpoint up. It billed unattended from the
            # last save until now: an upper bound, and it goes in the run's cost.
            since = self.state["open_session"]["started_at"]
            ids = await asyncio.to_thread(self.ops.orphan_endpoint)
            rate = self.rate()
            unsupervised = max(ago(self.state["updated_at"]), 0.0)
            self.state["gpu_sessions"].append({
                "kind": "orphan",
                "endpoint_ids": ids,
                "started_at": since,
                "ended_at": now(),
                "seconds": round(ago(since), 1),
                "unsupervised_s": round(unsupervised, 1),
                "usd_per_hour": rate,
                "usd": round(ago(since) * rate / 3600, 4),
            })
            resume["downtime_s"] = round(unsupervised, 1)
            self.state["open_session"] = None
            log(self.state, "orphan_endpoint_closed", endpoints=ids, downtime_s=resume["downtime_s"])
        self.state["resumes"].append(resume)
        save_state(self.run_dir, self.state)

    # -- the loop

    async def loop(self) -> None:
        while True:
            if self.stop_for_limit():
                return
            if self.in_stage("pending"):
                await self.plan_wave()
            elif self.in_stage("planned"):
                await self.render_wave()
            elif self.in_stage("rendered"):
                if not await self.judge_wave():
                    return  # the circuit breaker tripped: the rest waits for a resume
            elif self.voice and self.to_voice():
                await self.voice_wave()
                if self.state["outcome"]:
                    return  # the wave stopped short (a limit, or lines it couldn't bring home)
            else:
                return  # every dish is decided, and every line that could be spoken is home

    def in_stage(self, *stages: str) -> list[str]:
        return [rid for rid, r in self.state["records"].items() if r["stage"] in stages]

    def accepted(self) -> list[str]:
        """The records whose dish passed, voiced or not yet."""
        return self.in_stage(*DISH_DONE)

    def to_voice(self) -> list[str]:
        """What the voice wave still owes: a Job left open by a crash, or an
        accepted line that has never been spoken (and may still be)."""
        records = self.state["records"]
        open_jobs = [j for j in self.state["voice_jobs"] if not j.get("done")]
        unvoiced = [rid for rid in self.accepted()
                    if not records[rid]["voice"] and records[rid]["voice_tries"] < VOICE_TRIES]
        return open_jobs or unvoiced

    def stop_for_limit(self) -> bool:
        """A limit stops the run by refusing new work; what is in flight finishes."""
        reason = self.limit_hit()
        if reason:
            self.state["outcome"] = reason
            log(self.state, "limit_hit", outcome=reason)
        return bool(reason)

    def rate(self) -> float:
        return self.state["prices"]["usd_per_hour"]

    def gpu_usd(self) -> float:
        spent = sum(s["usd"] for s in self.state["gpu_sessions"])
        open_session = self.state["open_session"]
        if open_session:  # the Endpoint of this wave, billing right now
            spent += ago(open_session["started_at"]) * self.rate() / 3600
        return spent

    def llm_usd(self) -> float:
        """Two models, two price pairs: the judge (Nemotron) and the planner (GLM)."""
        jt, pt = self.state["judge"]["tokens"], self.state["planner"]["tokens"]
        return (round((jt[0] * settings.LLM_PRICE_PER_M[0] + jt[1] * settings.LLM_PRICE_PER_M[1]) / 1e6, 4)
                + round((pt[0] * settings.PLANNER_PRICE_PER_M[0] + pt[1] * settings.PLANNER_PRICE_PER_M[1]) / 1e6, 4))

    def limit_hit(self) -> str:
        limits = self.state["limits"]
        if self.gpu_usd() + self.llm_usd() >= limits["budget_usd"]:
            return "budget_limit"
        first = self.state["first_submit_at"]
        if first and ago(first) / 60 >= limits["deadline_min"]:
            return "deadline_exceeded"
        return ""

    # -- PLAN

    async def plan_wave(self) -> None:
        todo = self.in_stage("pending")
        log(self.state, "plan_wave", records=len(todo))
        gates = asyncio.Semaphore(PLAN_CONCURRENCY)

        async def one(rid: str) -> None:
            async with gates:
                try:
                    plan = await self.ops.plan(self.rows[rid])
                except Exception as error:  # the record stays pending: a resume plans it again
                    log(self.state, "plan_failed", record=rid, error=f"{type(error).__name__}: {error}"[:200])
                    return
            record = self.state["records"][rid]
            record["plan"] = {key: plan[key] for key in PlannerPlan.model_fields}
            record["stage"] = "planned"
            save_state(self.run_dir, self.state)

        await asyncio.gather(*(one(rid) for rid in todo))
        log(self.state, "plan_wave_done", planned=len(self.in_stage("planned", "rendered", *TERMINAL)))

    # -- RENDER

    async def render_wave(self) -> None:
        todo = self.in_stage("planned")
        if self.state["first_submit_at"] is None:
            self.state["first_submit_at"] = now()  # the run's clock starts at its first GPU submission
        self.state["open_session"] = {"kind": "render", "started_at": now(), "endpoint_id": None}
        save_state(self.run_dir, self.state)  # saved BEFORE the Endpoint exists: a crash here still closes it
        log(self.state, "endpoint_starting", records=len(todo))
        try:
            endpoint = await self.ops.start_endpoint()
            self.state["open_session"].update(endpoint_id=endpoint.get("id"), platform=endpoint.get("platform"))
            save_state(self.run_dir, self.state)
            log(self.state, "endpoint_ready", endpoint=endpoint.get("id"), platform=endpoint.get("platform"))
            for rid in todo:
                if self.stop_for_limit():
                    break
                await self.render_batch(rid, endpoint)
        finally:
            self.close_session(await self.ops.stop_endpoint())

    async def render_batch(self, rid: str, endpoint: dict) -> None:
        record, row = self.state["records"][rid], self.rows[rid]
        media = self.run_dir / rid / "media"
        options = self.state["limits"]["options_per_batch"]
        # The batch to render is the first one that isn't whole. After a retry
        # that is the next batch; after a crash mid-batch it is that same
        # batch, whose missing options are rendered or adopted from disk.
        batches = self.state["limits"]["max_dish_batches"]
        whole = {batch_no for batch_no in range(1, batches + 1)
                 if sum(o["batch"] == batch_no for o in record["options"]) >= options}
        batch_no = next(k for k in range(1, batches + 1) if k not in whole)
        for index in range(options):
            seed = settings.DISH_SEED + (batch_no - 1) * options + index
            if any(o["seed"] == seed for o in record["options"]):
                continue  # already rendered and recorded: never again
            path = self.on_disk(rid, media, batch_no, seed)
            adopted = path is not None
            if adopted:
                gen_s = None
            else:
                path, gen_s = await asyncio.to_thread(
                    self.ops.render, endpoint, row, record["plan"], batch_no, seed, media)
                self.rendered_now += 1
                self.state["renders"].append({"at": now(), "record": rid, "seed": seed, "batch": batch_no})
            record["options"].append({
                "batch": batch_no,
                "seed": seed,
                "path": str(Path(path).relative_to(self.run_dir)),
                "sha256": file_sha256(path),
                "gen_s": gen_s,
                "rendered_at": now(),
                "adopted": adopted,
            })
            record["first_rendered_at"] = record["first_rendered_at"] or now()
            if self.interrupt_after == self.rendered_now:
                self.ops.crash()  # the file is on disk, the state doesn't know: the resume must adopt it
            save_state(self.run_dir, self.state)
        done = [o for o in record["options"] if o["batch"] == batch_no]
        if len(done) == options:
            record["stage"] = "rendered"
            save_state(self.run_dir, self.state)

    def on_disk(self, rid: str, media: Path, batch_no: int, seed: int) -> Path | None:
        """An option the last invocation rendered but never saved — a whole file
        with the option's name. Half a file is removed and rendered again."""
        found = None
        for path in sorted(media.glob(f"{rid}_b{batch_no}_s{seed}_*.png")):
            if png_opens(path):
                found = path
            else:
                path.unlink()
        if found is not None and self.state["resumes"]:
            self.state["resumes"][-1]["adopted"].append(f"{rid} s{seed}")
            log(self.state, "option_adopted", record=rid, seed=seed, path=found.name)
        return found

    def close_session(self, cost: dict | None) -> None:
        """The Endpoint is down: its session joins the closed ones."""
        session = self.state["open_session"] or {}
        self.state["open_session"] = None
        if cost:
            self.state["gpu_sessions"].append({
                "kind": "render",
                "endpoint_id": session.get("endpoint_id"),
                "platform": session.get("platform"),
                "started_at": session.get("started_at"),
                "ended_at": now(),
                "seconds": round(cost["seconds"], 1),
                "usd_per_hour": cost["usd_per_hour"],
                "usd": round(cost["usd"], 4),
            })
        save_state(self.run_dir, self.state)

    # -- JUDGE

    async def judge_wave(self) -> bool:
        """False when the circuit breaker tripped: the wave stopped short."""
        todo = self.in_stage("rendered")
        if not todo:
            return True
        log(self.state, "judge_wave", records=len(todo))
        gates = asyncio.Semaphore(self.state["limits"]["judge_concurrency"])
        stopped = asyncio.Event()
        gave_up = []

        async def one(rid: str) -> None:
            async with gates:
                if stopped.is_set():
                    return
                try:
                    await self.judge_record(rid)
                except Exception as error:  # the judge gave up on this record after every retry
                    gave_up.append(rid)
                    log(self.state, "judge_gave_up", record=rid, error=f"{type(error).__name__}: {error}"[:200])
                    if len(gave_up) >= CIRCUIT_BREAKER:
                        stopped.set()

        await asyncio.gather(*(one(rid) for rid in todo))
        save_state(self.run_dir, self.state)
        if stopped.is_set():
            self.state["outcome"] = "judge_unavailable"
            log(self.state, "circuit_breaker", message="rerun with --resume when the Token Factory recovers")
            return False
        log(self.state, "judge_wave_done", accepted=len(self.accepted()), retrying=len(self.in_stage("planned")))
        return True

    # -- VOICE

    async def voice_wave(self) -> None:
        """The lines that are owed, in groups. A Job a crash left open is
        waited for, never submitted twice; the rest go into new groups, a few
        Jobs at a time."""
        records = self.state["records"]
        for job in [j for j in self.state["voice_jobs"] if not j.get("done")]:
            await self.voice_job(job)  # in sequence: an earlier invocation submitted them
            if self.state["outcome"]:
                return
        todo = [rid for rid in self.accepted()
                if not records[rid]["voice"] and records[rid]["voice_tries"] < VOICE_TRIES]
        size = max(1, self.state["limits"].get("voice_group_size", 25))
        groups = [todo[i:i + size] for i in range(0, len(todo), size)]
        if not groups:
            return
        log(self.state, "voice_wave", lines=len(todo), groups=len(groups))
        gates = asyncio.Semaphore(max(1, self.state["limits"].get("voice_parallel", 2)))

        async def one(group: list[str]) -> None:
            async with gates:
                if self.stop_for_limit():
                    return
                job = {"group": len(self.state["voice_jobs"]) + 1, "records": group,
                       "job_id": None, "submitted_at": now(), "done": False}
                self.state["voice_jobs"].append(job)  # the receipt, before the Job exists
                for rid in group:
                    records[rid]["voice_tries"] += 1
                save_state(self.run_dir, self.state)
                try:
                    job.update(await self.ops.submit_voices([self.rows[rid] for rid in group], job["group"]))
                except Exception as error:  # no Job: the wave says so, and the lines keep their try
                    job.update(done=True, error=f"{type(error).__name__}: {error}"[:200])
                    save_state(self.run_dir, self.state)
                    log(self.state, "voice_submit_failed", group=job["group"], error=job["error"])
                    return
                save_state(self.run_dir, self.state)  # the Job's id: a resume re-attaches to it
                await self.voice_job(job)

        await asyncio.gather(*(one(group) for group in groups))

    async def voice_job(self, job: dict) -> None:
        """One voice Job to its end: waited for, its cost booked, its lines
        brought home next to their dishes."""
        if not job.get("job_id"):  # the crash fell between the receipt and the Job's id
            job.update(done=True, error="submitted, but its Job id was never saved")
        else:
            result = None
            try:
                result = await self.ops.wait_voices(job)
            except Exception as error:
                # a wait that fails is NOT the end of the Job: it stays open in the
                # state and a resume re-attaches to it, never resubmits it (a wait
                # failure once marked these done and the resume paid the wave twice,
                # 2026-12-28 run). The receipt was saved before the Job existed.
                job["error"] = f"{type(error).__name__}: {error}"[:200]
                log(self.state, "voice_wait_failed", group=job["group"], error=job["error"])
                return
            if result is not None:
                job["state"] = result.get("state")
                if result.get("seconds") is not None:  # a Job bills from creation to end, whatever its state
                    self.state["gpu_sessions"].append({
                        "kind": "voice", "job_id": job["job_id"], "group": job["group"], "ended_at": now(),
                        "seconds": round(result["seconds"], 1),
                        "usd_per_hour": result["usd_per_hour"], "usd": round(result["usd"], 4),
                    })
                save_state(self.run_dir, self.state)
                if job["state"] == "COMPLETED":
                    await self.voice_home(job)
                    if self.state["outcome"]:
                        return
        job["done"] = True
        save_state(self.run_dir, self.state)

    async def voice_home(self, job: dict) -> None:
        """The lines of a finished voice Job, copied next to their dishes. A
        line the Job didn't write stays unvoiced: its record may try once more."""
        wanted = [rid for rid in job["records"] if rid in self.rows]
        try:
            paths = await self.ops.fetch_voices(job, [self.rows[rid] for rid in wanted])
        except Exception as error:  # the wavs are in the bucket: a resume fetches them, no new Job
            job["done"] = False
            self.state["outcome"] = "voice_incomplete"
            log(self.state, "voice_fetch_failed", group=job["group"],
                error=f"{type(error).__name__}: {error}"[:200])
            return
        for rid, path in paths.items():
            record = self.state["records"].get(rid)
            if path is None or record is None or record["stage"] not in DISH_DONE:
                continue
            record["voice"] = {"path": str(Path(path).relative_to(self.run_dir)), "job": job["job_id"]}
            record["stage"] = "voiced"
        save_state(self.run_dir, self.state)
        log(self.state, "voice_home", group=job["group"],
            voiced=sum(1 for path in paths.values() if path), lines=len(wanted))

    async def judge_record(self, rid: str) -> None:
        record, row = self.state["records"][rid], self.rows[rid]
        batch_no = max(o["batch"] for o in record["options"])
        for option in [o for o in record["options"] if o["batch"] == batch_no]:
            verdict = next((j for j in record["judged"] if j["seed"] == option["seed"]), None)
            if verdict is None:
                if self.stop_for_limit():
                    return
                self.judging += 1
                judge = self.state["judge"]
                judge["peak_parallel"] = max(judge["peak_parallel"], self.judging)
                try:
                    # the store answers for an option judged before a crash: no call, no cost
                    judgement = await self.ops.judge(row, self.run_dir / option["path"])
                finally:
                    self.judging -= 1
                ledger = self.state["judge"]
                ledger["hits" if judgement.cached else "calls"] += 1
                ledger["overloads"] += judgement.overloads
                ledger["waited_s"] = round(ledger["waited_s"] + judgement.waited_s, 1)
                ledger["tokens"] = [a + b for a, b in zip(ledger["tokens"], judgement.tokens)]
                verdict = {
                    "seed": option["seed"],
                    "verdict": judgement.review.verdict,
                    "problems": judgement.review.problems,
                    "fix": judgement.review.fix,
                    "garnish_notes": judgement.review.garnish_notes,
                    "judge_ms": judgement.judge_ms,
                    "cached": judgement.cached,
                    "at": now(),
                }
                record["judged"].append(verdict)
                save_state(self.run_dir, self.state)
            if verdict["verdict"] == "PASS":
                record["stage"] = "accepted"  # the first PASS is the dish
                record["passed"] = {"seed": option["seed"], "path": option["path"]}
                record["accepted_at"] = now()
                save_state(self.run_dir, self.state)
                log(self.state, "accepted", record=rid, seed=option["seed"], batch=batch_no,
                    garnish_notes=len(verdict["garnish_notes"]))
                return
        if batch_no >= self.state["limits"]["max_dish_batches"]:
            record["stage"] = "exhausted"
            log(self.state, "exhausted", record=rid, batches=batch_no)
        else:
            record["stage"] = "planned"  # the same prompt at the next seeds
            log(self.state, "retry", record=rid, next_batch=batch_no + 1)
        save_state(self.run_dir, self.state)

    # -- the end of an invocation

    def finish(self) -> None:
        state = self.state
        if not state["outcome"]:
            final = ("voiced", "exhausted") if self.voice else TERMINAL
            if len(self.in_stage(*final)) != len(state["records"]):
                if self.voice and not self.to_voice():
                    # dishes done, but lines left unspoken after their tries: a resume can't help
                    state["outcome"] = "voice_incomplete"
                    state["finished_at"] = now()
                else:
                    state["outcome"] = "controller_error"  # the loop ended with work left: never silently
            else:
                accepted = len(self.accepted())
                floor = state["limits"]["min_acceptance"]
                state["outcome"] = (
                    "queue_completed" if accepted / len(state["records"]) >= floor
                    else "acceptance_rate_below_minimum"
                )
                state["finished_at"] = now()
        self.write_traces()
        self.write_summary()
        save_state(self.run_dir, state)
        log(state, "finish", outcome=state["outcome"], accepted=len(self.accepted()),
            voiced=len(self.in_stage("voiced")))

    def write_summary(self) -> dict:
        report = summary(self.state, self.run_dir)
        (self.run_dir / "summary.json").write_text(json.dumps(report, indent=2))
        return report

    def write_traces(self) -> None:
        """One trace per record that has options, in the per-record format."""
        for rid, record in self.state["records"].items():
            if not record["options"]:
                continue
            row = self.rows[rid]
            card = Card(record=row, run_id=f"{self.state['run_id']}/{rid}", media_dir=self.run_dir / rid / "media")
            card.plan = PlannerPlan(**record["plan"]) if record["plan"] else None
            if record.get("voice"):
                card.voice = str(self.run_dir / record["voice"]["path"])
            for option in record["options"]:
                path = str(self.run_dir / option["path"])
                card.dishes.append(Dish(path, dish_prompt_for(row), option["seed"], option["batch"],
                                        option["sha256"], option["gen_s"]))
                judged = [j for j in record["judged"] if j["seed"] == option["seed"]]
                if judged:
                    j = judged[0]
                    card.reviews[path] = Judgement(
                        Review(verdict=j["verdict"], problems=j["problems"], fix=j["fix"],
                               garnish_notes=j["garnish_notes"]),
                        judge_ms=j["judge_ms"], cached=j["cached"],
                    )
            rendered = sum(o["gen_s"] or 0 for o in record["options"])
            costs = [{
                "item": "dish renders (share of the batch's Endpoint sessions)",
                "seconds": round(rendered, 1), "gen_s": round(rendered, 1),
                "usd_per_hour": self.rate(), "usd": rendered * self.rate() / 3600,
            }]
            if record.get("voice"):  # its share of a group's voice Job: the Job's time, split by its lines
                job = next((j for j in self.state["voice_jobs"] if j["job_id"] == record["voice"]["job"]), None)
                session = next((s for s in self.state["gpu_sessions"]
                                if s.get("kind") == "voice" and s.get("job_id") == record["voice"]["job"]), None)
                if job and session:
                    share = session["seconds"] / max(1, len(job["records"]))
                    costs.append({
                        "item": f"voice Job {job['job_id'][-6:]} (one of {len(job['records'])} lines)",
                        "seconds": round(share, 1), "gen_s": None,
                        "usd_per_hour": session["usd_per_hour"], "usd": share * session["usd_per_hour"] / 3600,
                    })
            trace = build_trace(card, card.run_id, costs=costs, prices=self.state["prices"])
            trace["batch"] = {"run_id": self.state["run_id"], "stage": record["stage"],
                              "passed": record["passed"], "batches": max(o["batch"] for o in record["options"])}
            path = self.run_dir / rid / "trace.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(trace, indent=2))


# --- the proof and the numbers --------------------------------------------------------------


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, int(q * len(ordered)))], 1)


def summary(state: dict, run_dir: Path) -> dict:
    """The run as numbers, in the shape of the course's summary.json (HW3) —
    with the proof that the resume paid nothing twice."""
    records = state["records"]
    accepted = [rid for rid, r in records.items() if r["stage"] in DISH_DONE]
    voiced = [rid for rid in accepted if records[rid].get("voice")]
    options = [(rid, o) for rid, r in records.items() for o in r["options"]]
    judged = [j for r in records.values() for j in r["judged"]]
    gpu_usd = round(sum(s["usd"] for s in state["gpu_sessions"]), 4)
    voice_usd = round(sum(s["usd"] for s in state["gpu_sessions"] if s.get("kind") == "voice"), 4)
    llm_usd = round(llm_cost(state["judge"]["tokens"][0] + state["planner"]["tokens"][0],
                             state["judge"]["tokens"][1] + state["planner"]["tokens"][1]), 4)
    resume = state["resumes"][-1] if state["resumes"] else None
    before = set(resume["recorded"]) if resume else set()
    # the proof: what was rendered before the last resume must still be there, unchanged,
    # and nothing of it was rendered again after it
    changed = 0
    for rid, option in options:
        if f"{rid} s{option['seed']}" in before:
            path = run_dir / option["path"]
            if not path.exists() or file_sha256(path) != option["sha256"]:
                changed += 1
    rendered_after = state["renders"][resume["renders"]:] if resume else state["renders"]
    regenerated = sorted(f"{r['record']} s{r['seed']}" for r in rendered_after
                         if f"{r['record']} s{r['seed']}" in before)
    first_batch = settings.DISH_SEED + state["limits"]["options_per_batch"]
    first_pass = [rid for rid in accepted if records[rid]["passed"]["seed"] < first_batch]

    def service(rid: str) -> float:
        r = records[rid]
        render = sum(o["gen_s"] or 0 for o in r["options"])
        judge = sum(j["judge_ms"] or 0 for j in r["judged"] if not j["cached"]) / 1000
        return round(render + judge, 1)

    def wall(rid: str) -> float:
        r = records[rid]
        if not r["accepted_at"] or not r["first_rendered_at"]:
            return 0.0
        start = datetime.fromisoformat(r["first_rendered_at"])
        return round((datetime.fromisoformat(r["accepted_at"]) - start).total_seconds(), 1)

    first = state["first_submit_at"]
    last = state["finished_at"] or state["updated_at"]
    return {
        "records": len(records),
        "completed_records": len(accepted),
        "outcome": state["outcome"] or "in_progress",
        "endpoint_ids": [s.get("endpoint_id") for s in state["gpu_sessions"] if s.get("endpoint_id")],
        "peak_parallel_judges": state["judge"]["peak_parallel"],
        "actual_wall_min": round(ago(first) / 60, 1) if first else None,
        "downtime_min": round(sum(r.get("downtime_s", 0) for r in state["resumes"]) / 60, 1),
        "total_cost_usd": round(gpu_usd + llm_usd, 4),
        "gpu_usd": gpu_usd,
        "llm_usd": llm_usd,
        "spot_rate_usd_per_hour": state["prices"]["usd_per_hour"],
        "accepted_illustrations": len(accepted),
        "voiced_records": len(voiced),
        "voice_jobs": sum(1 for j in state.get("voice_jobs", []) if j.get("state") == "COMPLETED"),
        "voice_usd": voice_usd,
        "rendered_illustrations": len(options),
        "reviewed_illustrations": len(judged),
        "first_pass_records": len(first_pass),
        "exhausted_records": sorted(rid for rid, r in records.items() if r["stage"] == "exhausted"),
        "acceptance_rate": round(len(accepted) / len(records), 4) if records else None,
        "min_acceptance": state["limits"]["min_acceptance"],
        "cost_per_accepted_asset_usd": round((gpu_usd + llm_usd) / len(accepted), 4) if accepted else None,
        "p50_service_s_per_asset": percentile([service(rid) for rid in accepted], 0.5),
        "p95_service_s_per_asset": percentile([service(rid) for rid in accepted], 0.95),
        "p50_wall_s_per_asset": percentile([wall(rid) for rid in accepted], 0.5),
        "p95_wall_s_per_asset": percentile([wall(rid) for rid in accepted], 0.95),
        "judge": {**state["judge"], "p50_ms": percentile([j["judge_ms"] for j in judged if j["judge_ms"]], 0.5),
                  "p95_ms": percentile([j["judge_ms"] for j in judged if j["judge_ms"]], 0.95)},
        "planner": state["planner"],
        "interruptions": len(state["resumes"]),
        "completed_before_interruption": sorted(before),
        "generated_on_resume": [f"{r['record']} s{r['seed']}" for r in rendered_after],
        "options_adopted_on_resume": [name for r in state["resumes"] for name in r.get("adopted", [])],
        "regenerated_count": len(regenerated),
        "regenerated": regenerated,
        "changed_fingerprints": changed,
        "verdict_cache_hits_since_resume": state["judge"]["hits"] - (resume["judge_hits_before"] if resume else 0),
        "resumable": state["outcome"] in ("", *SOFT_OUTCOMES),
    }
