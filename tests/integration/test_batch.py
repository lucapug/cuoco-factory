"""The batch driver, end to end, on fakes: real state file, real disk, real
verdict store, no platform and no model.

What is checked here is what the Reliability criterion asks of the batch:
the waves run in order, an Endpoint never bills while the judges think, a
limit stops new work and names the outcome, and — the Capstone Step — a
process that is killed mid-run is resumed without paying twice for anything.
That last one is played for real: a subprocess renders, dies by os._exit with
the Endpoint up and an option unsaved, and the resume closes the Endpoint,
adopts the option and finishes the record.
"""

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from fake_ops import fake_ops, read_log
from pipeline import settings
from pipeline.batch import Batch, load_rows, load_state, new_state, save_state, summary

HERE = Path(__file__).resolve().parent
KEYS = ("NEBIUS_API_KEY", "BUCKET", "HF_TOKEN")
LIMITS = {
    "budget_usd": 5.0,
    "deadline_min": 240.0,
    "options_per_batch": 4,
    "max_dish_batches": 2,
    "min_acceptance": 0.6,
    "judge_concurrency": 3,
}


def a_state(ids: list[str], **limits) -> dict:
    state = new_state("test-batch", load_rows(ids), {**LIMITS, **limits})
    state["prices"] = {"source": "fake", "usd_per_hour": 2.0, "read_at": None}
    return state


async def drive(run_dir: Path, state: dict, ops, resume: bool = False) -> dict:
    rows = load_rows(list(state["records"]))
    return await Batch(state, run_dir, rows, ops).run(resume=resume)


def offline_env() -> dict:
    """As on a machine without keys: not even the local .env is read."""
    env = {key: value for key, value in os.environ.items() if key not in KEYS}
    env["PYTHON_DOTENV_DISABLED"] = "1"
    return env


# --- the waves ----------------------------------------------------------------------------


def test_the_waves_run_in_order_and_the_endpoint_stops_before_the_judges(tmp_path):
    run_dir = tmp_path / "run"
    # 041 passes at its second option; 053 at its second batch; 095 never does
    verdicts = {"041": {8: "PASS"}, "053": {12: "PASS"}}

    state = asyncio.run(drive(run_dir, a_state(["041", "053", "095"]), fake_ops(run_dir, verdicts)))

    log = read_log(run_dir)
    first_seeds = [f"render:{rid}:1:{seed}" for rid in ("041", "053", "095") for seed in (7, 8, 9, 10)]
    assert log[:4] == ["plan:041", "plan:053", "plan:095", "endpoint:start"]
    assert log[4:16] == first_seeds and log[16] == "endpoint:stop"  # one warm Endpoint for the whole wave
    first_wave = log[:27]  # 3 plans, the first render wave (12 options) and its 10 verdicts
    for rid, judged in (("041", [7, 8]), ("053", [7, 8, 9, 10]), ("095", [7, 8, 9, 10])):
        assert [line for line in first_wave if line.startswith(f"judge:{rid}:")] == [f"judge:{rid}:{s}" for s in judged]
    # the first PASS stops a record's review; a retry is the next batch at new seeds, after a fresh Endpoint
    second = log[27:]  # after the first wave's judges
    assert second[:2] == ["endpoint:start", "render:053:2:11"]
    assert "render:041" not in " ".join(second)  # an accepted record is never rendered again
    assert second[:10] == ["endpoint:start"] + [f"render:{rid}:2:{seed}" for rid in ("053", "095") for seed in (11, 12, 13, 14)] + ["endpoint:stop"]
    assert [line for line in second if line.startswith("judge:053:")] == ["judge:053:11", "judge:053:12"]
    assert [line for line in second if line.startswith("judge:095:")] == [f"judge:095:{s}" for s in (11, 12, 13, 14)]

    records = state["records"]
    assert {rid: r["stage"] for rid, r in records.items()} == {
        "041": "accepted", "053": "accepted", "095": "exhausted"
    }
    assert records["053"]["passed"] == {"seed": 12, "path": records["053"]["options"][5]["path"]}
    assert len(records["095"]["options"]) == 8 == len(records["095"]["judged"])
    assert state["judge"]["calls"] == 16 and state["judge"]["peak_parallel"] == 3

    report = summary(state, run_dir)
    assert report["outcome"] == "queue_completed"
    assert report["accepted_illustrations"] == 2 and report["rendered_illustrations"] == 20
    assert report["reviewed_illustrations"] == 16 and report["first_pass_records"] == 1
    assert report["exhausted_records"] == ["095"]
    assert report["gpu_usd"] == pytest.approx(0.34)  # two Endpoint sessions
    assert report["cost_per_accepted_asset_usd"] == round((0.34 + report["llm_usd"]) / 2, 4)
    assert report["regenerated_count"] == 0 and report["interruptions"] == 0
    # one trace per record, in the per-record format
    trace = json.loads((run_dir / "041" / "trace.json").read_text())
    assert trace["schema_version"] == 3 and trace["batch"]["stage"] == "accepted"
    assert [d["verdict"] for d in trace["dishes"]] == ["RETRY", "PASS", None, None]
    assert trace["dishes"][1]["judge_ms"] >= 0 and trace["dishes"][1]["sha256"]
    assert trace["canon"]["dish_prompt"].startswith(settings.STYLE_PREFIX)


def test_a_finished_run_resumed_does_nothing_twice(tmp_path):
    run_dir = tmp_path / "run"
    verdicts = {"041": {7: "PASS"}}
    asyncio.run(drive(run_dir, a_state(["041"]), fake_ops(run_dir, verdicts)))
    before = read_log(run_dir)

    state = asyncio.run(drive(run_dir, load_state(run_dir), fake_ops(run_dir, verdicts), resume=True))

    assert read_log(run_dir) == before  # not a plan, not a render, not a judge
    report = summary(state, run_dir)
    assert report["outcome"] == "queue_completed" and report["interruptions"] == 1


# --- the limits ---------------------------------------------------------------------------


def test_the_budget_stops_new_work_and_names_the_outcome(tmp_path):
    run_dir = tmp_path / "run"

    state = asyncio.run(drive(run_dir, a_state(["041"], budget_usd=0.3), fake_ops(run_dir, {}, session_usd=0.2)))

    log = read_log(run_dir)
    # the first session cost 0.2, under the budget: a second wave started — its
    # session brought the run to 0.4, and nothing new was started after that
    assert log.count("endpoint:start") == 2 and log.count("endpoint:stop") == 2
    assert state["outcome"] == "budget_limit"
    report = summary(state, run_dir)
    assert report["total_cost_usd"] >= 0.4 and report["resumable"] is False


def test_below_the_acceptance_floor_the_outcome_says_so(tmp_path):
    run_dir = tmp_path / "run"
    limits = {"min_acceptance": 0.8, "max_dish_batches": 1}

    state = asyncio.run(drive(run_dir, a_state(["041", "053"], **limits), fake_ops(run_dir, {})))

    assert state["outcome"] == "acceptance_rate_below_minimum"
    assert {rid: r["stage"] for rid, r in state["records"].items()} == {"041": "exhausted", "053": "exhausted"}
    assert summary(state, run_dir)["acceptance_rate"] == 0


# --- a dead judge, and a verdict bought before a crash --------------------------------------


def test_a_dead_judge_stops_the_wave_and_a_resume_finishes_it(tmp_path):
    run_dir = tmp_path / "run"
    dead = frozenset({"053", "095"})

    state = asyncio.run(drive(run_dir, a_state(["041", "053", "095"]),
                              fake_ops(run_dir, {"041": {7: "PASS"}}, judge_down=dead)))

    # two records whose judge gave up trip the breaker: the third keeps its verdicts
    assert state["outcome"] == "judge_unavailable"
    assert {rid: r["stage"] for rid, r in state["records"].items()} == {
        "041": "accepted", "053": "rendered", "095": "rendered"
    }
    assert summary(state, run_dir)["resumable"] is True

    # the Token Factory is back: the resume judges the two that waited, and renders nothing again
    back = {"041": {7: "PASS"}, "053": {8: "PASS"}, "095": {9: "PASS"}}
    renders = len([line for line in read_log(run_dir) if line.startswith("render:")])
    state = asyncio.run(drive(run_dir, load_state(run_dir), fake_ops(run_dir, back), resume=True))

    assert state["outcome"] == "queue_completed"
    assert all(r["stage"] == "accepted" for r in state["records"].values())
    assert len([line for line in read_log(run_dir) if line.startswith("render:")]) == renders == 12


def test_a_verdict_bought_before_a_crash_is_not_bought_again(tmp_path):
    run_dir = tmp_path / "run"
    asyncio.run(drive(run_dir, a_state(["041"], max_dish_batches=1), fake_ops(run_dir, {})))
    assert len([line for line in read_log(run_dir) if line.startswith("judge:")]) == 4

    # the crash fell between the store's save and the state's: the verdicts are
    # in the store and gone from the state
    state = load_state(run_dir)
    state["records"]["041"].update(judged=[], stage="rendered")
    save_state(run_dir, state)
    state = asyncio.run(drive(run_dir, state, fake_ops(run_dir, {}), resume=True))

    assert len([line for line in read_log(run_dir) if line.startswith("judge:")]) == 4  # no call
    assert state["judge"]["hits"] == 4
    report = summary(state, run_dir)
    assert report["verdict_cache_hits_since_resume"] == 4 and report["regenerated_count"] == 0
    assert [j["cached"] for j in state["records"]["041"]["judged"]] == [True] * 4


# --- the interruption, played for real -----------------------------------------------------

RUNNER = """
import asyncio, sys
from pathlib import Path
repo, here, run_dir = sys.argv[1:4]
sys.path[:0] = [repo, here]
from pipeline.batch import Batch, load_rows, new_state
from fake_ops import fake_ops
rows = load_rows(["041"])
limits = {"budget_usd": 5.0, "deadline_min": 240.0, "options_per_batch": 4,
          "max_dish_batches": 2, "min_acceptance": 0.8, "judge_concurrency": 3}
state = new_state("crash-batch", rows, limits)
state["prices"] = {"source": "fake", "usd_per_hour": 2.0, "read_at": None}
asyncio.run(Batch(state, Path(run_dir), rows, fake_ops(Path(run_dir)), interrupt_after=3).run())
"""


def test_a_killed_process_is_resumed_without_paying_twice(tmp_path):
    run_dir = tmp_path / "run"
    run_dir.mkdir()

    # a driver that dies by os._exit after its third render: no cleanup runs
    killed = subprocess.run(
        [sys.executable, "-c", RUNNER, str(settings.ROOT), str(HERE), str(run_dir)],
        cwd=tmp_path, env=offline_env(), capture_output=True, text=True, timeout=120,
    )
    assert killed.returncode == 3, killed.stderr
    first_leg = read_log(run_dir)
    assert first_leg == ["plan:041", "endpoint:start", "render:041:1:7", "render:041:1:8", "render:041:1:9"]
    state = load_state(run_dir)
    assert [o["seed"] for o in state["records"]["041"]["options"]] == [7, 8]  # the third is on disk, not in the state
    assert state["open_session"]["endpoint_id"] == "endpoint-fake-1"  # and an Endpoint is, as far as the state knows, billing

    state = asyncio.run(drive(run_dir, state, fake_ops(run_dir, {"041": {10: "PASS"}}), resume=True))

    # the resume closes the orphan Endpoint, adopts the unsaved option, renders only the rest
    assert read_log(run_dir)[len(first_leg):] == [
        "orphans:closed", "endpoint:start", "render:041:1:10", "endpoint:stop",
        "judge:041:7", "judge:041:8", "judge:041:9", "judge:041:10",
    ]
    record = state["records"]["041"]
    assert record["stage"] == "accepted" and record["passed"]["seed"] == 10
    assert [(o["seed"], o["adopted"]) for o in record["options"]] == [(7, False), (8, False), (9, True), (10, False)]

    report = summary(state, run_dir)
    assert report["completed_before_interruption"] == ["041 s7", "041 s8"]
    assert report["options_adopted_on_resume"] == ["041 s9"]
    assert report["generated_on_resume"] == ["041 s10"]
    # the proof: nothing recorded before the crash was rendered again or changed, and no verdict was bought twice
    assert report["regenerated_count"] == 0 and report["changed_fingerprints"] == 0
    assert report["verdict_cache_hits_since_resume"] == 0  # no verdict existed before the crash
    assert [s["kind"] for s in state["gpu_sessions"]] == ["orphan", "render"]
    assert state["gpu_sessions"][0]["endpoint_ids"] == ["endpoint-fake-1"]
    assert state["gpu_sessions"][0]["unsupervised_s"] >= 0
    assert report["outcome"] == "queue_completed" and report["interruptions"] == 1
    assert (run_dir / "summary.json").exists()


# --- one driver per run, and the script's dry run ------------------------------------------


def test_one_driver_per_run_directory(tmp_path):
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "CLAIM").write_text(json.dumps({"pid": 1, "at": "earlier"}))  # pid 1 is always alive

    with pytest.raises(SystemExit, match="another driver"):
        asyncio.run(drive(run_dir, a_state(["041"]), fake_ops(run_dir), resume=True))
    (run_dir / "state.json").write_text("{}")  # a run already lives here: a new one can't
    with pytest.raises(SystemExit, match="is a run already"):
        asyncio.run(drive(run_dir, a_state(["041"]), fake_ops(run_dir)))
    assert read_log(run_dir) == []  # refused before anything was asked of the outside


def test_a_resume_without_live_shows_the_plan_and_warns_about_an_endpoint_left_running(tmp_path):
    """Seen for real on 2026-12-21: a resume launched without --live did nothing,
    and the orphan Endpoint billed on for another minute."""
    run_dir = tmp_path / "run"
    state = a_state(["041"])
    state["open_session"] = {"kind": "render", "started_at": "2026-12-21T15:36:34+00:00",
                             "endpoint_id": "endpoint-fake-1"}
    save_state(run_dir, state)
    script = settings.ROOT / "scripts" / "batch_100.py"

    done = subprocess.run(
        [sys.executable, str(script), "--resume", str(run_dir)],
        cwd=tmp_path, env=offline_env(), capture_output=True, text=True, timeout=120,
    )

    assert done.returncode == 0, done.stderr
    assert "DRY RUN of the resume of test-batch: nothing started." in done.stdout
    assert "'pending': 1" in done.stdout and "WARNING" in done.stdout and "rerun with --live" in done.stdout
    assert read_log(run_dir) == []  # and nothing was asked of the outside


def test_the_batch_script_dry_run_starts_nothing(tmp_path):
    script = settings.ROOT / "scripts" / "batch_100.py"

    done = subprocess.run(
        [sys.executable, str(script), "--records", "041,053,095"],
        cwd=tmp_path, env=offline_env(), capture_output=True, text=True, timeout=120,
    )

    assert done.returncode == 0, done.stderr
    assert "DRY RUN: 3 records, nothing started, no cost." in done.stdout
    assert "The dish, component by component:" in done.stdout  # the prompt of each record
    assert "Defining components" in done.stdout  # and its two-level brief
    assert list(tmp_path.iterdir()) == []



def test_the_driver_overload_callback_resolves_its_log_helper():
    # latent NameError class: the callback only fires on a live 529 (found
    # 2026-12-22, first Token Factory flapping of the 095 probes)
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(
        "batch100_driver", Path(__file__).parents[2] / "scripts" / "batch_100.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert callable(module.log)
