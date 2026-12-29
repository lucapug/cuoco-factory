"""The clip batch: accepted dish -> I2V pilots -> margin canvases -> the v19 rig.

The recipe of record 095 (`final-095-v19.mp4`, byte-match controlled in the
suite) applied to a list of records, in the voice-group pattern: ONE Wan Job
loads the model once and pilots every record; ONE SDXL Job loads once and
outpaints every canvas (a Job's disk is ephemeral — warmth means fewer Jobs,
the director's call of 2026-12-28). Pan frames are extracted locally: no
ffmpeg in the worker. Composition, voice mux, title and caption are OFFLINE
per record; every final mp4 carries the AI disclosure in its metadata
(the recipe-book cover carries the visible line).

    uv run python scripts/clip_batch.py --records 001,021 --live   # the two grouped Jobs + compose
    uv run python scripts/clip_batch.py --records 001 --compose-only
"""

import argparse
import asyncio
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from pipeline import gpu_tools, gpu_utils, settings
from pipeline.settings import ROOT, RUNS_DIR

SOURCE_RUN = "20261228T104751Z-batch"  # the run the accepted assets come from
PILOT_PROMPT = MARGIN_PROMPT = (
    "a rustic Italian kitchen continuation, wooden credenza and cabinets "
    "softly blurred in the background, warm morning light, empty wooden "
    "table surface in the foreground"
)
PAN_FIRST, PAN_LAST = 32, 80  # the pan phase inside the 81-frame pilot
MARGIN_W = 134  # the 095 canvas: margins + 134
AI_DISCLOSURE = "AI-generated media — dishes, voice and motion are synthetic (recipe-book series)"
TITLES = {  # the 095 format, director-approved: Title case + (dish gloss) + spoken caption
    "001": ("Carbonara", "(The Roman spaghetti, egg and guanciale)",
            "Cream in carbonara? Never — it is forbidden!"),
    "021": ("Lasagne Verdi", "(Spinach lasagne with ragù and béchamel)",
            "Six layers of happiness!"),
    "064": ("Tiramisù", "(Espresso-soaked layers under mascarpone)",
            "Pick me up — today we celebrate!"),
    "045": ("Arancina", "(The Sicilian fried rice ball with a ragù heart)",
            "Round or cone-shaped, always good!"),
    "025": ("Risotto Alla Milanese", "(Saffron risotto, Milan's gold)",
            "Saffron is true gold!"),
    "009": ("Pizza Margherita", "(Tomato, mozzarella and basil — the flag on the table)",
            "Red, white and green: the flag on the table!"),
    "036": ("Panna Cotta", "(Set cream, soft at heart)",
            "Firm outside, tender inside!"),
    "039": ("Bistecca Alla Fiorentina", "(The Florentine T-bone, charred and rare)",
            "High fire, rosy heart!"),
    "072": ("Goulasch Friulano", "(Friuli's paprika beef stew)",
            "The paprika reaches all the way to Trieste!"),
}
CLIPS_DIR = RUNS_DIR / "clip-batch"


def accepted_assets(state: dict, run_dir: Path, rid: str):
    record = state["records"][rid]
    dish = run_dir / record["passed"]["path"]
    voice = run_dir / record["voice"]["path"]
    if not dish.is_file() or not voice.is_file():
        raise SystemExit(f"{rid}: accepted dish or voice missing ({dish}, {voice})")
    return dish, voice


def pilot_items(rids: list[str], remote: str) -> list[dict]:
    """The grouped Wan request, record by record: the 095 pin, per-record paths.
    Pure: the caller does the uploads (and the state comes from the run, tested
    upstream)."""
    return [{"name": rid, "image": f"/data/{remote}/first_frame_{rid}.png",
             "prompt": PILOT_PROMPT, "negative_prompt": settings.DISH_NEGATIVE_PROMPT,
             "out": f"/data/{remote}/pilot_{rid}.mp4", "seed": 7,
             "width": 832, "height": 480, "num_frames": 81, "fps": 16,
             "steps": 20, "guidance_scale": 1.0, "guidance_scale_2": 1.0}
            for rid in rids]


async def grouped_pilots(rids: list[str], state: dict, source: Path) -> None:
    """One Wan Job, one model load, one pilot per record."""
    local = CLIPS_DIR / "group-pilots"
    local.mkdir(parents=True, exist_ok=True)
    remote = "cuoco/runs/clip-batch/group-pilots"
    items = []
    for rid in rids:
        dish, _ = accepted_assets(state, source, rid)
        gpu_tools.s3("cp", str(dish), f"s3://{settings.BUCKET}/{remote}/first_frame_{rid}.png")
    items = pilot_items(rids, remote)
    request_path = local / "request.json"
    request_path.write_text(json.dumps({"items": items}))
    script = gpu_tools.job_input(ROOT / "jobs" / "wan_i2v_pilot.py", "the grouped pilot script")
    job = gpu_tools.ns.Job(
        name=f"video-pilot-group-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}",
        image=settings.WORKER_IMAGE,
        command=["python", "/job/wan_i2v_pilot.py", "/job/request.json"],
        gpu="h100", pricing="spot", timeout="3h", disk="500Gi",
        volumes=[f"s3://{settings.BUCKET}:/data"],
        env={"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {},
        inject_files=[f"{script.resolve()}:/job/wan_i2v_pilot.py",
                      f"{request_path.resolve()}:/job/request.json"],
    ).create()
    print(f"grouped pilots Job {job.id[-6:]} submitted ({len(items)} items)", flush=True)
    started = time.monotonic()
    await asyncio.to_thread(job.wait)
    if job.status != "COMPLETED":
        raise SystemExit(f"pilot Job ended {job.status}: nebius ai job logs {job.id}")
    for rid in rids:
        target = CLIPS_DIR / rid
        target.mkdir(parents=True, exist_ok=True)
        gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/pilot_{rid}.mp4",
                     str(target / "pilot.mp4"))
    gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/latency.json", str(local / "latency.json"))
    print(f"grouped pilots done in {(time.monotonic() - started) / 60:.1f} min", flush=True)


def margin_items(rids: list[str], remote: str) -> list[dict]:
    """The grouped SDXL request: one canvas per record, native 1024×512, the
    095 margin width. Pure."""
    return [{"name": rid, "frames_dir": f"/data/{remote}/frames-{rid}",
             "out_dir": f"/data/{remote}/{rid}", "first_frame": PAN_FIRST,
             "last_frame": PAN_LAST, "canvas_w": 1024, "canvas_h": 512,
             "margin": MARGIN_W, "prompt": MARGIN_PROMPT,
             "negative_prompt": settings.DISH_NEGATIVE_PROMPT,
             "seed": 7, "steps": 25, "guidance": 5.5, "fps": 16}
            for rid in rids]


async def grouped_margins(rids: list[str]) -> None:
    """One SDXL Job, one load, one margin canvas per record."""
    import imageio.v3 as iio

    local = CLIPS_DIR / "group-margins"
    local.mkdir(parents=True, exist_ok=True)
    remote = "cuoco/runs/clip-batch/group-margins"
    for rid in rids:
        frames_dir = local / f"frames-{rid}"
        frames_dir.mkdir(parents=True, exist_ok=True)
        frames = iio.imread(CLIPS_DIR / rid / "pilot.mp4", index=None)
        for i in range(PAN_FIRST, PAN_LAST + 1):
            iio.imwrite(frames_dir / f"f{i:04d}.png", frames[i])
            gpu_tools.s3("cp", str(frames_dir / f"f{i:04d}.png"),
                         f"s3://{settings.BUCKET}/{remote}/frames-{rid}/f{i:04d}.png")
    items = margin_items(rids, remote)
    request_path = local / "request.json"
    request_path.write_text(json.dumps({"items": items}))
    script = gpu_tools.job_input(ROOT / "jobs" / "outpaint_margin.py", "the grouped margin script")
    job = gpu_tools.ns.Job(
        name=f"outpaint-margin-group-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}",
        image=settings.WORKER_IMAGE,
        command=["python", "/job/outpaint_margin.py", "/job/request.json"],
        gpu="h100", pricing="spot", timeout="3h", disk="500Gi",
        volumes=[f"s3://{settings.BUCKET}:/data"],
        env={"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {},
        inject_files=[f"{script.resolve()}:/job/outpaint_margin.py",
                      f"{request_path.resolve()}:/job/request.json"],
    ).create()
    print(f"grouped margins Job {job.id[-6:]} submitted ({len(items)} items)", flush=True)
    started = time.monotonic()
    await asyncio.to_thread(job.wait)
    if job.status != "COMPLETED":
        raise SystemExit(f"margin Job ended {job.status}: nebius ai job logs {job.id}")
    for rid in rids:
        margins = CLIPS_DIR / rid / "margins"
        margins.mkdir(parents=True, exist_ok=True)
        for i in range(PAN_FIRST, PAN_LAST + 1):
            gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/{rid}/margins/f{i:04d}.png",
                         str(margins / f"f{i:04d}.png"))
    gpu_tools.s3("cp", f"s3://{settings.BUCKET}/{remote}/latency.json", str(local / "latency.json"))
    print(f"grouped margins done in {(time.monotonic() - started) / 60:.1f} min", flush=True)


def compose(rid: str, local: Path, voice: Path) -> Path:
    """The 095 recipe, per record: OFFLINE, local only."""
    title, title_en, caption = TITLES[rid]
    out = local / f"final-{rid}-v19.mp4"
    command = ["uv", "run", "python", "scripts/video_compose.py",
               str(local / "pilot.mp4"), str(out), str(local / "margins"), str(MARGIN_W),
               "--title", title, "--title-en", title_en, "--caption", caption,
               "--voice", str(voice)]
    subprocess.run(command, check=True, capture_output=True, text=True)
    marked = out.with_name(out.name.replace(".mp4", ".marked.mp4"))
    import imageio_ffmpeg  # the rig's own bundled ffmpeg: the machine's PATH may not have one
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ffmpeg, "-y", "-i", str(out), "-map", "0", "-c", "copy",
                    "-metadata", f"comment={AI_DISCLOSURE}",
                    "-metadata", f"description={AI_DISCLOSURE}", str(marked)],
                   check=True, capture_output=True, text=True)
    marked.replace(out)
    silent = out.with_name(out.name.replace(".mp4", ".silent.mp4"))
    silent.unlink(missing_ok=True)  # the rig's no-audio intermediate: keep the folder unambiguous
    return out


async def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--records", required=True, help="comma-separated record ids")
    parser.add_argument("--source-run", default=SOURCE_RUN)
    parser.add_argument("--live", action="store_true", help="run the two grouped GPU stages")
    parser.add_argument("--compose-only", action="store_true", help="skip the GPU stages")
    args = parser.parse_args(argv)
    ids = args.records.split(",")

    source = RUNS_DIR / args.source_run
    state = json.loads((source / "state.json").read_text())
    missing = [rid for rid in ids if rid not in TITLES]
    if missing:
        raise SystemExit("no approved title/caption for: " + ", ".join(missing))

    todo = [rid for rid in ids
            if args.live and not (CLIPS_DIR / rid / "pilot.mp4").is_file()]
    if todo:
        accepted_assets(state, source, todo[0])  # fail fast on missing assets
        await grouped_pilots(todo, state, source)
        await grouped_margins(todo)

    for rid in ids:
        _, voice = accepted_assets(state, source, rid)
        out = compose(rid, CLIPS_DIR / rid, voice)
        print(f"[{rid}] composed: {out}", flush=True)
    print("\nfinals:")
    for rid in ids:
        print("  ", CLIPS_DIR / rid / f"final-{rid}-v19.mp4")
    print("upload with: aws s3 sync runs/clip-batch/ s3://$BUCKET/cuoco/runs/clip-batch/")


if __name__ == "__main__":
    asyncio.run(main())
