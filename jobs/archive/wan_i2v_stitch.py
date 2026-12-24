"""Two-phase clip in one Job (the two-movement grammar): load Wan once, sample
clip A (zoom-out, 33 frames = ~2 s) from the keyframe, condition clip B
(pan left, 48 frames = 3 s) on A's last frame, then export A, B and the
stitched clip. One Job pays the weights' download and the model load once
for both phases (a fresh container per Job would download them twice).

Reads request.json:

    {"image": "/data/<png>", "out_dir": "/data/<dir>",
     "prompt_a": "...", "prompt_b": "...", "negative_prompt": "...",
     "seed": 7, "width": 832, "height": 480, "fps": 16,
     "frames_a": 33, "frames_b": 48, "steps": 20,
     "guidance_scale": 1.0, "guidance_scale_2": 1.0}

Writes <out_dir>/clip_a.mp4, clip_b.mp4, stitch.mp4 and latency.json. The
santa-worker image ships diffusers and Wan2.2, so no venv and no pip.
"""

import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

request = json.loads(Path(sys.argv[1]).read_text())
image_path = request["image"]
out_dir = Path(request["out_dir"])
out_dir.mkdir(parents=True, exist_ok=True)

print(f"stitch: {image_path} -> {out_dir}", flush=True)
started = time.monotonic()

import torch  # the worker image ships the CUDA stack
from diffusers import WanImageToVideoPipeline
from diffusers.utils import export_to_video
from PIL import Image, ImageOps

load_started = time.monotonic()
print("loading Wan2.2-I2V (first call downloads the weights)...", flush=True)
pipe = WanImageToVideoPipeline.from_pretrained(
    "Wan-AI/Wan2.2-I2V-A14B-Diffusers", torch_dtype=torch.bfloat16
).to("cuda")
load_s = time.monotonic() - load_started
print(f"model loaded in {load_s:.1f} s", flush=True)

width, height = request["width"], request["height"]
with Image.open(image_path) as still:
    first_frame = ImageOps.fit(still.convert("RGB"), (width, height))


def sample(image, prompt, num_frames, seed_offset):
    generator = torch.Generator(device="cuda").manual_seed(request.get("seed", 7) + seed_offset)
    started = time.monotonic()
    frames = pipe(
        image=image,
        prompt=prompt,
        negative_prompt=request.get("negative_prompt") or None,
        num_frames=num_frames,
        width=width,
        height=height,
        num_inference_steps=request.get("steps", 20),
        guidance_scale=request.get("guidance_scale", 1.0),
        guidance_scale_2=request.get("guidance_scale_2", 1.0),
        generator=generator,
    ).frames[0]
    print(f"sampled {len(frames)} frames in {time.monotonic() - started:.1f} s", flush=True)
    return frames


frames_a = sample(first_frame, request["prompt_a"], request.get("frames_a", 33), 0)
# the pipeline returns float arrays: to PIL with an explicit range check
last = frames_a[-1]
if not isinstance(last, Image.Image):
    arr = np.asarray(last)
    print(f"last frame: dtype {arr.dtype}, range {float(arr.min())}..{float(arr.max())}", flush=True)
    if arr.dtype != np.uint8:
        arr = (arr * 255).astype(np.uint8) if float(arr.max()) <= 1.5 else np.clip(arr, 0, 255).astype(np.uint8)
    last = Image.fromarray(arr)
frames_b = sample(last, request["prompt_b"], request.get("frames_b", 48), 1)

# export AND copy each clip before assembling the next one: a late failure
# must not lose the sampled frames again (run 3 lost both at the stitch)
local = Path("/tmp")
for name, data in (("clip_a.mp4", frames_a), ("clip_b.mp4", frames_b)):
    export_to_video(data, str(local / name), fps=request.get("fps", 16))
    shutil.copyfile(local / name, out_dir / name)
    print(f"written: {out_dir / name}", flush=True)

stitched = np.concatenate([frames_a, frames_b], axis=0)
export_to_video(stitched, str(local / "stitch.mp4"), fps=request.get("fps", 16))
# the mp4 muxer needs a seekable file: export on local disk, then copyFILE
# to the bucket mount (the mount rejects copy's chmod — found 2026-12-22)
shutil.copyfile(local / "stitch.mp4", out_dir / "stitch.mp4")
print(f"written: {out_dir / 'stitch.mp4'} ({len(stitched)} frames)", flush=True)

latency = {
    "load_s": round(load_s, 1),
    "frames_a": len(frames_a),
    "frames_b": len(frames_b),
    "total_s": round(time.monotonic() - started, 1),
}
latency_local = Path("/tmp/latency.json")
latency_local.write_text(json.dumps(latency, indent=2))
shutil.copyfile(latency_local, out_dir / "latency.json")
print("stitch done", flush=True)
