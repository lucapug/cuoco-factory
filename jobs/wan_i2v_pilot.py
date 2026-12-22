"""Video pilot (road B, one-off): animate the accepted dish with Wan2.2-I2V
inside the santa-worker Job, straight from the Module 1 recipe
(`batch_inference.load_video_model` + `animate`). Reads request.json:

    {"image": "/data/<png>", "prompt": "...", "negative_prompt": "...",
     "out": "/data/<mp4>", "seed": 7, "width": 832, "height": 480,
     "num_frames": 81, "fps": 16, "steps": 20,
     "guidance_scale": 1.0, "guidance_scale_2": 1.0}

Writes `<out>` plus `latency.json` next to it. The santa-worker image ships
diffusers and Wan2.2, so no venv and no pip: the only long wait is the
weights' first download (~tens of GB, HF_TOKEN helps).
"""

import json
import sys
import time
from pathlib import Path

request = json.loads(Path(sys.argv[1]).read_text())
image_path = request["image"]
out = Path(request["out"])
out.parent.mkdir(parents=True, exist_ok=True)

print(f"video pilot: {image_path} -> {out}", flush=True)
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

with Image.open(image_path) as still:
    first_frame = ImageOps.fit(still.convert("RGB"), (request["width"], request["height"]))

generator = torch.Generator(device="cuda").manual_seed(request.get("seed", 7))
sample_started = time.monotonic()
frames = pipe(
    image=first_frame,
    prompt=request["prompt"],
    negative_prompt=request.get("negative_prompt") or None,
    num_frames=request.get("num_frames", 81),
    width=request["width"],
    height=request["height"],
    num_inference_steps=request.get("steps", 20),
    guidance_scale=request.get("guidance_scale", 1.0),
    guidance_scale_2=request.get("guidance_scale_2", 1.0),
    generator=generator,
).frames[0]
sample_s = time.monotonic() - sample_started
print(f"sampling done in {sample_s:.1f} s ({len(frames)} frames)", flush=True)

import shutil

# the mp4 muxer needs a seekable file: export on the container's local disk,
# then copy to the bucket mount — copyFILE, not copy: the mount rejects the
# chmod that copy runs after the data is written (found 2026-12-22, third attempt)
local_clip = Path("/tmp") / out.name
export_to_video(frames, str(local_clip), fps=request.get("fps", 16))
shutil.copyfile(local_clip, out)
print(f"clip written: {out} ({local_clip.stat().st_size} bytes)", flush=True)

latency = {
    "load_s": round(load_s, 1),
    "sample_s": round(sample_s, 1),
    "total_s": round(time.monotonic() - started, 1),
    "frames": len(frames),
}
latency_local = Path("/tmp/latency.json")
latency_local.write_text(json.dumps(latency, indent=2))
shutil.copyfile(latency_local, out.parent / "latency.json")
print("pilot done", flush=True)
