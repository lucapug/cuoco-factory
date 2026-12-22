"""The fakes the batch tests drive the driver with: no platform, no model, a
real disk. The driver sees them through `Ops`; a test reads what they were
asked to do in one log file, which survives the process — so a test can read
the calls of an invocation that was killed and of the resume that followed."""

import asyncio
from pathlib import Path
from types import SimpleNamespace

from PIL import Image

import pipeline.judge as judge_module
from pipeline.batch import Ops, hard_exit
from pipeline.judge import Review, VerdictStore

PLAN = {
    "negative_prompt": "pine branches",
    "motion_prompt": "the camera pulls back",
    "caption_en": "Grandma is never wrong!",
}


def read_log(run_dir: Path) -> list[str]:
    """What the fakes were asked to do so far, in order, across every process."""
    path = run_dir / "fake_ops.log"
    return path.read_text().splitlines() if path.exists() else []


def fake_ops(
    run_dir: Path,
    verdicts: dict | None = None,
    *,
    session_usd: float = 0.17,
    session_seconds: float = 306.0,
    crash=None,
    judge_down: frozenset = frozenset(),
) -> Ops:
    """The driver's outside, faked.

    verdicts: record id -> {seed: "PASS" | "RETRY"}; a seed not listed gets RETRY.
    judge_down: record ids whose judge gives up every time, as a dead Token Factory would.
    crash: what `--interrupt-after` calls; the real os._exit unless a test says otherwise.
    """
    verdicts = verdicts or {}
    store = VerdictStore(run_dir / "verdicts.json")
    run_dir.mkdir(parents=True, exist_ok=True)
    counter, sessions = [0], []

    def note(line: str) -> None:
        with open(run_dir / "fake_ops.log", "a") as f:
            f.write(line + "\n")

    async def plan(record: dict) -> dict:
        note(f"plan:{record['id']}")
        return dict(PLAN)

    async def start_endpoint() -> dict:
        sessions.append(1)
        note("endpoint:start")
        return {"id": f"endpoint-fake-{len(sessions)}", "url": "http://dish-endpoint",
                "token": "fake", "platform": "gpu-fake"}

    async def stop_endpoint() -> dict:
        note("endpoint:stop")
        return {"seconds": session_seconds, "usd_per_hour": session_usd * 3600 / session_seconds,
                "usd": session_usd}

    def render(endpoint, record, plan, batch_no, seed, media_dir):
        note(f"render:{record['id']}:{batch_no}:{seed}")
        media_dir.mkdir(parents=True, exist_ok=True)
        counter[0] += 1
        path = media_dir / f"{record['id']}_b{batch_no}_s{seed}_fake{counter[0]}.png"
        # the color comes from the option's seed and batch: the same option is the same bytes
        Image.new("RGB", (8, 8), (seed % 200 + 20, batch_no * 60, 90)).save(path)
        return str(path), 0.2

    async def judge(record: dict, path: Path):
        seed = int(Path(path).name.split("_s")[1].split("_")[0])
        if record["id"] in judge_down:
            note(f"judge_down:{record['id']}")
            raise ConnectionError("529 System is overloaded: every attempt spent")
        verdict = verdicts.get(record["id"], {}).get(seed, "RETRY")

        async def call(agent, image, **kwargs):
            note(f"judge:{record['id']}:{seed}")
            await asyncio.sleep(0.01)  # a judge takes a moment: records in parallel overlap
            refused = verdict == "RETRY"
            return SimpleNamespace(
                output=Review(verdict=verdict, problems=["no pine nuts visible"] if refused else [],
                              fix="add slim pine nuts" if refused else ""),
                usage=SimpleNamespace(input_tokens=100, output_tokens=20),
            )

        judge_module.judge = call  # the store calls the judge through this name
        return await store.judge(None, path, brief=f"brief of {record['id']}", model="fake")

    def orphan_endpoint() -> list[str]:
        note("orphans:closed")
        return ["endpoint-fake-1"]  # the Endpoint the killed invocation left up

    return Ops(plan, start_endpoint, stop_endpoint, render, judge, orphan_endpoint,
               crash=crash or hard_exit)
