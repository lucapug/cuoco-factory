"""Check a run against the SLO written before it (course lesson 4.4, capstone port).

    uv run python scripts/slo_check.py --run runs/<run_id>            # the table, into the run's slo.md
    uv run python scripts/slo_check.py --run runs/<run_id> --check    # exit 1 when a target fails

The three targets live in slo.yaml at the repo root, written BEFORE the run
(2026-12-28, from measured anchors — see the `why` fields). The numbers are the
run's own summary: pipeline.batch.summary() over the run's state.json, the same
source batch_100.py prints from, so the check can never disagree with the run.
A number that cannot be computed fails: what cannot be shown does not pass.

The decision rule (course 4.4): **go** if the SLO passes and readiness.md has no
red row; **go with conditions** if every red row has an owner and a date;
otherwise **no-go**. The decision itself is the director's and is written in
slo.md outside the generated block.
"""

import argparse
import json
from pathlib import Path

import yaml

from pipeline.batch import load_state, summary
from pipeline.settings import ROOT

START, END = "<!-- slo-check:start -->", "<!-- slo-check:end -->"
DECISION = """## Go / no-go decision

The rule: **go** if the SLO passes and `readiness.md` has no red row. **Go with
conditions** if the SLO passes and every red row has an owner and a date.
Otherwise **no-go**.

_Write the decision and the reason in two or three sentences._
"""
TABLE = {
    "success_rate": ("Success rate (accepted / drawn)", "min"),
    "p95_time_per_asset_s": ("p95 wall time per accepted asset (s)", "max"),
    "cost_per_accepted_asset_usd": ("Cost per accepted asset (USD)", "max"),
}
# the slo.yaml keys, and where each comes from in the run summary
KEYS = {
    "success_rate": "acceptance_rate",
    "p95_time_per_asset_s": "p95_wall_s_per_asset",  # redeclared 2026-12-29: wall, waves included
    "cost_per_accepted_asset_usd": "cost_per_accepted_asset_usd",
}


def check(run_dir: Path, slo_path: Path, gate: bool) -> int:
    slo = yaml.safe_load(slo_path.read_text())
    state = load_state(run_dir)
    numbers = summary(state, run_dir)
    rows = []
    failed = False
    for key, target in slo.items():
        if key not in KEYS or not ({"min", "max"} & target.keys()):
            raise SystemExit(f"slo.yaml: '{key}' needs a min or a max, one of {', '.join(KEYS)}")
        actual = numbers.get(KEYS[key])
        direction = target.get("min") and "min" or "max"
        bound = target[direction]
        ok = actual is not None and (actual >= bound if direction == "min" else actual <= bound)
        failed = failed or not ok
        why = " ".join(target["why"].split())
        rows.append(
            f"| {TABLE[key][0]} | {bound} | {'—' if actual is None else actual} | "
            f"{'✓' if ok else '✗'} | {why} |"
        )
        if actual is None:
            failed = True
    header = [
        f"# SLO check — {run_dir.name}",
        "",
        f"Targets: `{slo_path.relative_to(ROOT)}`, written before the run.",
        f"Outcome of the run at check time: **{numbers.get('outcome')}**",
        "",
        "| Target | Bound | Actual | Pass | Why (from slo.yaml) |",
        "|---|---|---|---|---|",
    ]
    evidence = [
        "",
        "## Where the numbers come from",
        "",
        f"- run: `{run_dir.name}` (state.json → `pipeline.batch.summary()`, the batch_100.py source)",
        f"- accepted {numbers['accepted_illustrations']} / records {numbers['records']}"
        f" (exhausted: {numbers['exhausted_records'] or 'none'}), rendered {numbers['rendered_illustrations']},",
        f"- cost: total {numbers['total_cost_usd']} USD = gpu {numbers['gpu_usd']} (voice included: {numbers['voice_usd']}) + llm {numbers['llm_usd']},",
        f"- interruptions {numbers['interruptions']}, regenerated on resume {numbers['regenerated_count']}",
        f"  (the interruption-recovery proof: what was rendered before must be there unchanged),",
        f"- judge {state.get('config', {}).get('judge_model', 'n/a')},"
        f" {state.get('limits', {}).get('judge_concurrency')} judges in parallel,"
        f" peak {numbers['peak_parallel_judges']}, overload wait {numbers['judge'].get('waited_s', 0)} s",
    ]
    if numbers.get("interruptions", 0) == 0:
        evidence.append("- **no real interruption in this run**: readiness row 1 (recovery) has no evidence yet")
    text = run_dir / "slo.md"
    generated = "\n".join(header + rows + evidence + ["", START, DECISION, END])
    if text.exists():
        previous = text.read_text()
        body = previous.split(START)[0].rstrip() if START in previous else previous.rstrip()
        text.write_text(body + "\n\n" + generated + "\n")
    else:
        text.write_text(generated + "\n")
    for line in header + rows:
        print(line)
    print(f"\nwritten: {text}")
    if gate and failed:
        print("SLO FAILED: exit 1")
        return 1
    return 0


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True, help="the run folder (with its state.json)")
    parser.add_argument("--slo", default=str(ROOT / "slo.yaml"))
    parser.add_argument("--check", action="store_true", help="exit 1 when a target fails")
    args = parser.parse_args(argv)
    run_dir = Path(args.run) if Path(args.run).is_absolute() else ROOT / args.run
    if not (run_dir / "state.json").exists():
        raise SystemExit(f"{run_dir}: no state.json — is this a batch_100.py run?")
    raise SystemExit(check(run_dir, Path(args.slo), args.check))


if __name__ == "__main__":
    main()
