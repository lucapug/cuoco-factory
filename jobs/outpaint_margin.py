"""Generated pan margin (the director's outpainting question, 2026-12-23):
the pan's left strip is not transported — it is GENERATED, frame by frame,
by SD-inpainting conditioned on the scene. The driver extracts the pan-phase
frames locally and uploads them as PNGs (the worker has no ffmpeg on PATH);
the job pastes each into a wider canvas with the scene on the right and the
strip masked on the left; the same seed per frame keeps the generated
kitchen coherent while the pan slides the scene ~2 px per step.

Reads request.json:

    {"frames_dir": "/data/<dir with fNNNN.png>", "out_dir": "/data/<dir>",
     "first_frame": 32, "last_frame": 80,
     "canvas_w": 960, "canvas_h": 480, "margin": 128,
     "prompt": "...", "negative_prompt": "...",
     "seed": 7, "steps": 25, "guidance": 7.5}

Writes <out_dir>/margins.mp4 (the full canvas frames) + latency.json.
"""

import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

request = json.loads(Path(sys.argv[1]).read_text())
# a grouped request carries "items" — one model load, several canvases (the
# voice-group pattern: a Job's disk is ephemeral, so warmth means fewer Jobs)
items = request.get("items") or [request]
loaded = None  # the pipe loads lazily before the first item's frames

print(f"outpaint margin: {len(items)} item(s)", flush=True)
started = time.monotonic()

from PIL import Image


def run_item(item: dict, pipe, load_s: float, started: float) -> None:
    out_dir = Path(item["out_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    frames_dir = Path(item["frames_dir"])
    first, last = item["first_frame"], item["last_frame"]
    scenes = [Image.open(frames_dir / f"f{f:04d}.png").convert("RGB") for f in range(first, last + 1)]
    print(f"{len(scenes)} scene frames read from {item['frames_dir']}", flush=True)

    generator = torch.Generator(device="cuda").manual_seed(item.get("seed", 7))
    gen_started = time.monotonic()
    generated = 0
    # native SDXL canvas (1024x512): the washed/mush failures were off-canon sizes
    GW, GH = item["canvas_w"], item["canvas_h"]
    GM = item["margin"]
    margins_dir = out_dir / "margins"
    margins_dir.mkdir(exist_ok=True)
    for i, scene in enumerate(scenes):
        # the scene pastes at NATIVE size (1:1 — a resized paste pops at the
        # zoom-to-pan handoff), vertically centered; the thin bands above and
        # below are masked and generated, then cropped away in the compose
        canvas = Image.new("RGB", (GW, GH))
        vy = (GH - scene.height) // 2
        canvas.paste(scene, (GM, vy))
        mask = Image.new("L", (GW, GH), 0)
        mask.paste(Image.new("L", (GM, GH), 255), (0, 0))
        if vy > 0:
            mask.paste(Image.new("L", (GW - GM, vy), 255), (GM, 0))
            mask.paste(Image.new("L", (GW - GM, vy), 255), (GM, GH - vy))
        result = pipe(
            prompt=item["prompt"],
            negative_prompt=item.get("negative_prompt") or None,
            image=canvas,
            mask_image=mask,
            width=GW,
            height=GH,
            num_inference_steps=item.get("steps", 25),
            guidance_scale=item.get("guidance", 5.5),
            generator=generator,
        ).images[0]
        # manual composite: ONLY the strip comes from the model — the scene stays
        # pixel-perfect (SDXL-inpainting re-synthesizes unmasked areas at odd sizes)
        out_frame = canvas.copy()
        out_frame.paste(result.crop((0, 0, GM, GH)), (0, 0))
        # PNG round-trip: the mp4 path came back BGR and lossy (found live)
        out_frame.save(margins_dir / f"f{first + i:04d}.png")
        generated += 1
        if i % 10 == 0 or i == len(scenes) - 1:
            print(f"frame {first + i}: outpainted ({time.monotonic() - gen_started:.0f} s total)", flush=True)

    # margins_dir IS out_dir/margins on the bucket mount: the frames are already
    # persisted as they are written (run 4 died copying each PNG onto itself)
    print(f"written: {len(list(margins_dir.glob('f*.png')))} margin frames", flush=True)

    return {
        "load_s": round(load_s, 1),
        "frames": generated,
        "gen_s": round(time.monotonic() - gen_started, 1),
        "total_s": round(time.monotonic() - started, 1),
    }


import torch  # the worker image ships the CUDA stack
from diffusers import StableDiffusionXLInpaintPipeline

pipe, load_s = None, 0.0
latencies = {}
for k, item in enumerate(items):
    if pipe is None:
        load_started = time.monotonic()
        print("loading SDXL-inpainting (first call downloads the checkpoint)...", flush=True)
        pipe = StableDiffusionXLInpaintPipeline.from_pretrained(
            "diffusers/stable-diffusion-xl-1.0-inpainting-0.1",
            torch_dtype=torch.float16,
            variant="fp16",
        ).to("cuda")
        load_s = time.monotonic() - load_started
        print(f"model loaded in {load_s:.1f} s", flush=True)
    print(f"item {k}: {item['frames_dir']}", flush=True)
    latencies[item.get("name", str(k))] = run_item(item, pipe, load_s, started)
print("margin batch done", flush=True)

out_dir = Path(items[-1]["out_dir"])
latency_local = Path("/tmp/latency.json")
latency_local.write_text(json.dumps(latencies, indent=2))
shutil.copyfile(latency_local, out_dir / "latency.json" if out_dir else Path("/tmp/latency.json"))
print("outpaint done", flush=True)
