"""One-off check of the voice Job plumbing, outside the agent's gate.

The gate rightly kept the voice from running while no dish got PASS, but the
Job path itself (santa-worker + KPipeline(lang_code="i", voice="im_nicola"))
hasn't been exercised yet. This driver runs the same Job directly for recipe
041's line, then reports the WAV's duration:

    .venv/bin/python -m pipeline.test_voice
"""

import wave
from datetime import datetime, timezone
from pathlib import Path

from pipeline import settings
from pipeline.gpu_tools import jobs, run_voice_job
from pipeline.gpu_utils import delete_unfinished_jobs, print_costs
from pipeline.settings import ROOT

VOICE_LINE = "La nonna non sbaglia mai!"


def main() -> None:
    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-voicetest"
    media_dir = ROOT / "pipeline" / "runs" / run_id / "media"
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
