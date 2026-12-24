"""Generated-pan-margin probe (director's outpainting question, 2026-12-23):
a ticketed H100 Job outpaints the pan's left strip with SD-inpainting,
conditioned on the scene, frame by frame over the pilot's tail
(`jobs/outpaint_margin.py`), and the canvas clip comes back from the bucket.
The pan frames are extracted locally and uploaded as PNGs: the worker has
no ffmpeg on PATH (found live, 2026-12-23).

    uv run python scripts/outpaint_margin_pilot.py
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import imageio.v3 as iio

import nebius_serverless as ns

from pipeline import gpu_tools, gpu_utils, settings

PILOT = Path("runs/video-pilot-095/095/media/pilot.mp4")
PROMPT = (
    "a rustic Italian kitchen continuation, wooden credenza and cabinets "
    "softly blurred in the background, warm morning light, empty wooden "
    "table surface in the foreground"
)
NEGATIVE = settings.DISH_NEGATIVE_PROMPT  # no people: nobody's hands in the strip


def main() -> None:
    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    gpu_tools.refresh_prices()
    if not PILOT.is_file():
        raise SystemExit(f"pilot clip not found: {PILOT}")

    remote = "cuoco/runs/outpaint-margin-095"
    local_dir = Path("runs/outpaint-margin-095/media")
    local_dir.mkdir(parents=True, exist_ok=True)

    # extract the pan-phase frames locally (imageio bundles ffmpeg here)
    frames = iio.imread(PILOT, index=None)
    pan = frames[32:81]
    for i, frame in enumerate(pan):
        iio.imwrite(local_dir / f"f{32 + i:04d}.png", frame)
    print(f"{len(pan)} pan frames extracted locally", flush=True)
    for i in range(len(pan)):
        gpu_tools.s3("cp", str(local_dir / f"f{32 + i:04d}.png"),
                     f"s3://{settings.BUCKET}/{remote}/frames/f{32 + i:04d}.png")

    request = json.dumps(
        {
            "frames_dir": f"/data/{remote}/frames",
            "out_dir": f"/data/{remote}",
            "first_frame": 32,
            "last_frame": 80,
            "canvas_w": 1024,
            "canvas_h": 512,
            "margin": 134,
            "prompt": PROMPT,
            "negative_prompt": NEGATIVE,
            "seed": 7,
            "steps": 25,
            "guidance": 5.5,
            "fps": 16,
        }
    )
    request_path = local_dir / "request.json"
    request_path.write_text(request)
    script = gpu_tools.job_input(Path(__file__).parents[1] / "jobs" / "outpaint_margin.py", "the outpaint job script")

    name = f"outpaint-margin-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    started = time.monotonic()
    job = ns.Job(
        name=name,
        image=settings.WORKER_IMAGE,
        command=["python", "/job/outpaint_margin.py", "/job/request.json"],
        gpu="h100",
        pricing="spot",
        timeout="1h",
        disk="500Gi",
        volumes=[f"s3://{settings.BUCKET}:/data"],
        env={"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {},
        inject_files=[
            f"{script.resolve()}:/job/outpaint_margin.py",
            f"{request_path.resolve()}:/job/request.json",
        ],
    ).create()
    gpu_tools.jobs.append(job)
    print(f"Job {job.id} submitted ({name})", flush=True)
    job.wait()
    print(f"Job {job.id[-6:]}: {job.status} after {time.monotonic() - started:.1f} s", flush=True)
    if job.status != "COMPLETED":
        raise SystemExit(f"Job {job.id} ended {job.status}: see nebius ai job logs {job.id}")

    for i in range(32, 81):
        gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/margins/f{i:04d}.png",
                     str(local_dir / "margins" / f"f{i:04d}.png"))
    gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/latency.json", str(local_dir / "latency.json"))
    print(f"margins: {local_dir / 'margins'}/")
    print(f"latency: {(local_dir / 'latency.json').read_text()}")
    gpu_utils.print_costs()


if __name__ == "__main__":
    main()
