"""One-off video pilot (road B): a ticketed H100 Job animates the accepted
095 dish with Wan2.2-I2V (`jobs/wan_i2v_pilot.py`, the Module 1 recipe) from
a zoom-out prompt, and the clip comes back from the bucket. The pilot measures
what the sprite template needs: does the unpinned camera land with the left
third clean and the plate composed right?

    uv run python scripts/video_pilot.py   # submits, waits (~20-40 min: weights download), downloads

Sonda crop-stretch (23 dic): `--crop 0.6 --focus-y 0.64 --run-id video-pilot-095-stretch`
torna un primo frame più stretto (il piatto riempie la cornice) così il medesimo
zoom-out percorre più strada e l'atterraggio lascia spazio alla sinistra per lo
sprite. Il crop è già aspect-corretto sull'output, così l'ImageOps.fit del Job
non recide una seconda volta.
"""

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import nebius_serverless as ns

from pipeline import gpu_tools, gpu_utils, settings

FIRST_FRAME = Path("runs/20261222T114930Z-batch/095/media/095_b1_s7_20261222-125326_zqr.png")
PROMPT = (
    "The camera slowly zooms out from the plate of lagane e ceci on the rustic "
    "wooden table, revealing the vintage Italian kitchen with its wooden credenza "
    "and cabinets softly blurred in the background, warm morning light, gentle "
    "smooth motion, the plate stays in the frame"
)
NEGATIVE = settings.DISH_NEGATIVE_PROMPT  # anti-signature tail v2


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--crop", type=float, default=1.0, help="keep this fraction of the first frame's width (0 < f <= 1)")
    ap.add_argument("--focus-y", type=float, default=0.5, help="vertical center of the crop, fraction of image height")
    ap.add_argument("--run-id", default="video-pilot-095", help="run folder in runs/ and cuoco/runs/ on the bucket")
    args = ap.parse_args()

    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    gpu_tools.refresh_prices()

    run_id = args.run_id
    remote = f"cuoco/runs/{run_id}"
    local_dir = Path("runs") / run_id / "095" / "media"
    local_dir.mkdir(parents=True, exist_ok=True)

    first_frame = FIRST_FRAME
    if not 1.0 > args.crop > 0.0:
        raise SystemExit(f"--crop must be in (0, 1), got {args.crop}")
    if args.crop < 1.0:
        # aspect-matched to the output so the Job's ImageOps.fit only resizes
        from PIL import Image

        with Image.open(FIRST_FRAME) as im:
            w, h = im.size
            cw = round(w * args.crop)
            ch = round(cw * 480 / 832)
            cy = round(h * args.focus_y)
            x0 = (w - cw) // 2
            y0 = min(max(cy - ch // 2, 0), h - ch)
            first_frame = local_dir / "first_frame_crop.png"
            im.crop((x0, y0, x0 + cw, y0 + ch)).save(first_frame)
            print(f"crop {args.crop}: box ({x0}, {y0}, {x0 + cw}, {y0 + ch}) -> {first_frame}")

    # the accepted dish photo travels to the bucket the Job mounts at /data
    gpu_tools.s3("cp", str(first_frame), f"s3://{settings.BUCKET}/{remote}/first_frame.png")

    request = json.dumps(
        {
            "image": f"/data/{remote}/first_frame.png",
            "prompt": PROMPT,
            "negative_prompt": NEGATIVE,
            "out": f"/data/{remote}/pilot.mp4",
            "seed": 7,
            "width": 832,
            "height": 480,
            "num_frames": 81,
            "fps": 16,
            "steps": 20,
            "guidance_scale": 1.0,
            "guidance_scale_2": 1.0,
        }
    )
    request_path = local_dir / "request.json"
    request_path.write_text(request)
    script = gpu_tools.job_input(Path(__file__).parents[1] / "jobs" / "wan_i2v_pilot.py", "the pilot script")

    name = f"video-pilot-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    started = time.monotonic()
    job = ns.Job(
        name=name,
        image=settings.WORKER_IMAGE,  # Sana + Wan2.2 + Kokoro + ffmpeg, diffusers inside
        command=["python", "/job/wan_i2v_pilot.py", "/job/request.json"],
        gpu="h100",
        pricing="spot",
        timeout="2h",  # the weights' first download is the long wait
        disk="500Gi",
        volumes=[f"s3://{settings.BUCKET}:/data"],
        env={"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {},
        inject_files=[
            f"{script.resolve()}:/job/wan_i2v_pilot.py",
            f"{request_path.resolve()}:/job/request.json",
        ],
    ).create()
    gpu_tools.jobs.append(job)
    print(f"Job {job.id} submitted ({name})", flush=True)
    job.wait()
    print(f"Job {job.id[-6:]}: {job.status} after {time.monotonic() - started:.1f} s", flush=True)
    if job.status != "COMPLETED":
        raise SystemExit(f"Job {job.id} ended {job.status}: see nebius ai job logs {job.id}")

    clip = local_dir / "pilot.mp4"
    gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/pilot.mp4", str(clip))
    gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/latency.json", str(local_dir / "latency.json"))
    print(f"clip: {clip}")
    print(f"latency: {(local_dir / 'latency.json').read_text()}")
    gpu_utils.print_costs()


if __name__ == "__main__":
    main()
