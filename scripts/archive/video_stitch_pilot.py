"""Two-movement clip probe (director's via of 2026-12-23): a ticketed H100 Job
loads Wan once and samples both phases of the two-movement grammar from the
mid-field keyframe — clip A zooms out (~2 s), clip B pans left (~3 s) from A's
last frame — and writes A, B and the stitch to the bucket
(`jobs/wan_i2v_stitch.py`).

    uv run python scripts/video_stitch_pilot.py --image runs/keyframe-midfield-095/key_s9_*.png
"""

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import nebius_serverless as ns

from pipeline import gpu_tools, gpu_utils, settings

PROMPT_A = (
    "The camera slowly zooms out from the plate of lagane e ceci on the rustic "
    "wooden table, revealing the vintage Italian kitchen with its wooden credenza "
    "and cabinets softly blurred in the background, warm morning light, gentle "
    "smooth motion, the plate stays in the frame"
)
PROMPT_B = (
    "The camera slowly pans to the left across the scene, the plate shifting "
    "toward the right side of the frame while more of the wooden table opens up "
    "on the left, gentle smooth motion, warm morning light, the scene itself "
    "does not move"
)
NEGATIVE = settings.DISH_NEGATIVE_PROMPT  # anti-signature tail; people stay out (sprite)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--image", required=True, help="the keyframe PNG to animate")
    ap.add_argument("--run-id", default="video-stitch-095")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    gpu_tools.refresh_prices()

    image = Path(args.image)
    if not image.is_file():
        raise SystemExit(f"keyframe not found: {image}")
    remote = f"cuoco/runs/{args.run_id}"
    local_dir = Path("runs") / args.run_id / "095" / "media"
    local_dir.mkdir(parents=True, exist_ok=True)

    gpu_tools.s3("cp", str(image), f"s3://{settings.BUCKET}/{remote}/keyframe.png")

    request = json.dumps(
        {
            "image": f"/data/{remote}/keyframe.png",
            "out_dir": f"/data/{remote}",
            "prompt_a": PROMPT_A,
            "prompt_b": PROMPT_B,
            "negative_prompt": NEGATIVE,
            "seed": args.seed,
            "width": 832,
            "height": 480,
            "fps": 16,
            "frames_a": 33,
            "frames_b": 48,
            "steps": 20,
            "guidance_scale": 1.0,
            "guidance_scale_2": 1.0,
        }
    )
    request_path = local_dir / "request.json"
    request_path.write_text(request)
    script = gpu_tools.job_input(Path(__file__).parents[1] / "jobs" / "wan_i2v_stitch.py", "the stitch job script")

    name = f"video-stitch-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    started = time.monotonic()
    job = ns.Job(
        name=name,
        image=settings.WORKER_IMAGE,  # Sana + Wan2.2 + Kokoro + ffmpeg, diffusers inside
        command=["python", "/job/wan_i2v_stitch.py", "/job/request.json"],
        gpu="h100",
        pricing="spot",
        timeout="2h",  # the weights' first download is the long wait
        disk="500Gi",
        volumes=[f"s3://{settings.BUCKET}:/data"],
        env={"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {},
        inject_files=[
            f"{script.resolve()}:/job/wan_i2v_stitch.py",
            f"{request_path.resolve()}:/job/request.json",
        ],
    ).create()
    gpu_tools.jobs.append(job)
    print(f"Job {job.id} submitted ({name})", flush=True)
    job.wait()
    print(f"Job {job.id[-6:]}: {job.status} after {time.monotonic() - started:.1f} s", flush=True)
    if job.status != "COMPLETED":
        raise SystemExit(f"Job {job.id} ended {job.status}: see nebius ai job logs {job.id}")

    for name in ("clip_a.mp4", "clip_b.mp4", "stitch.mp4", "latency.json"):
        gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/{name}", str(local_dir / name))
    print(f"clips: {local_dir / 'stitch.mp4'}")
    print(f"latency: {(local_dir / 'latency.json').read_text()}")
    gpu_utils.print_costs()


if __name__ == "__main__":
    main()
