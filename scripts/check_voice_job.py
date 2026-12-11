"""One-off check of the voice Job plumbing, outside the agent's gate.

Runs the same voice Job the agent would start, directly, for recipe 041's
line, then reports the WAV's duration. It costs a cold spot Job (a few cents),
so it is a script and not a test: it proves the platform side that no offline
test can see — the worker image, the in-Job install, the model load.

    uv run python scripts/check_voice_job.py
"""

import wave
from datetime import datetime, timezone

from pipeline import settings
from pipeline.gpu_tools import jobs, run_voice_job
from pipeline.gpu_utils import delete_unfinished_jobs, print_costs
from pipeline.settings import RUNS_DIR

VOICE_LINE = "La nonna non sbaglia mai!"


def main() -> None:
    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-voicetest"
    media_dir = RUNS_DIR / run_id / "media"
    try:
        path = run_voice_job(VOICE_LINE, run_id, media_dir)
    finally:
        delete_unfinished_jobs([job.id for job in jobs])

    with wave.open(path, "rb") as f:
        seconds = f.getnframes() / f.getframerate()
        print(f"voice WAV: {path}")
        print(f"duration: {seconds:.1f} s, {f.getframerate()} Hz, {f.getnchannels()} channel(s)")
    print_costs()


if __name__ == "__main__":
    main()
