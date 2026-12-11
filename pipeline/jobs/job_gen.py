"""Recipe assets as a Nebius Job, for the Il Cuoco pipeline.

Adapted from the course repo (02-multi-agent-media-workflows/code/job_gen.py,
MIT, DataTalksClub "Production AI Agents for Generative Media"): it runs inside
the Module 1 worker image (docker.io/mnrozhkov/santa-worker:v0.1.0), which has
Sana, Wan2.2 and Kokoro plus ffmpeg, with the Module 1 code in /app.

The request is a small JSON file:

    {"kind": "images",  "prompts": ["..."], "width": 1024, "height": 1024, "out": "/data/runs/<name>"}
    {"kind": "speech",  "text": "...", "lang_code": "i", "voice": "im_nicola", "out": "/data/runs/<name>"}

/data is the bucket. The Job writes image-<i>.png or voice-<i>.wav there, plus
metrics.json with the model load time and the generation time of each asset
(`load_s`, `latency_s`, as in Module 1's metrics_batch.json). The model loads
once per Job: the fixed cost F is paid once per Job, not once per asset.
"""

import json
import sys
import time
import wave
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, "/app")  # the worker's own code: common.py, models.py


def now() -> str:
    # timezone.utc, not datetime.UTC: runs on the worker image's Python, whatever its version
    return datetime.now(timezone.utc).isoformat()  # noqa: UP017


def log(message: str) -> None:
    print(f"{now()} {message}", flush=True)  # shows up in `nebius ai job logs`


def make_images(
    prompts: list[str], out: Path, width: int, height: int
) -> tuple[float, list[float]]:
    """Load Sana once, then make one image per prompt. Returns the load time and each image's time."""
    import torch

    from common import load_pipeline
    from models import SANA

    spec = SANA.with_overrides(width=width, height=height)  # Sana needs multiples of 32

    start = time.monotonic()
    pipe = load_pipeline(spec)
    load_s = time.monotonic() - start
    log(f"image model loaded in {load_s:.1f} s")

    gen_s = []
    for i, prompt in enumerate(prompts):
        start = time.monotonic()
        # a different seed per image, so two similar prompts still give two different options
        generator = torch.Generator(device="cuda").manual_seed(spec.seed + i)
        image = pipe(prompt=prompt, **spec.params, generator=generator).images[0]
        gen_s.append(time.monotonic() - start)
        image.save(out / f"image-{i}.png")  # a PNG can be written to the bucket mount directly
        log(f"image-{i}.png in {gen_s[-1]:.1f} s")
    return load_s, gen_s


def save_wav(audio, path: Path, sample_rate: int = 24000) -> None:
    """Write a 16-bit mono WAV from Kokoro's float audio, with stdlib only."""
    samples = audio.numpy() if hasattr(audio, "numpy") else np.asarray(audio)
    samples = np.clip(samples, -1.0, 1.0)
    pcm = (samples * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(pcm.tobytes())


def make_speech(pipeline, text: str, out: Path, voice: str, speed: float, index: int) -> float:
    """Voice one line with a loaded Kokoro pipeline. Returns the generation time."""
    start = time.monotonic()
    for i, result in enumerate(pipeline(text, voice=voice, speed=speed)):
        save_wav(result.audio, out / f"voice-{index}-{i}.wav")
    gen_s = time.monotonic() - start
    log(f"voice-{index}-*.wav in {gen_s:.1f} s")
    return gen_s


def main(request_path: str) -> None:
    request = json.loads(Path(request_path).read_text())
    kind = request["kind"]
    out = Path(request["out"])
    out.mkdir(parents=True, exist_ok=True)

    started_at = now()
    if kind == "images":
        log(f"images: {str(request['prompts'])[:80]}")
        load_s, gen_s = make_images(request["prompts"], out, request["width"], request["height"])
        gen_s = [sum(gen_s)]
    elif kind == "speech":
        # Kokoro loads once, then voices every variant: [{"text": ..., "speed": ...}]
        variants = request.get("variants") or [{"text": request["text"], "speed": 1.0}]
        log(f"speech: {str(variants)[:100]}")
        start = time.monotonic()
        from kokoro import KPipeline

        pipeline = KPipeline(lang_code=request["lang_code"], repo_id="hexgrad/Kokoro-82M")
        load_s = time.monotonic() - start
        log(f"voice model loaded in {load_s:.1f} s")
        gen_s = [
            make_speech(
                pipeline,
                variant["text"],
                out,
                request["voice"],
                variant.get("speed", 1.0),
                index=i,
            )
            for i, variant in enumerate(variants)
        ]
    else:
        raise ValueError(f"unknown kind: {kind}")
    log(f"generated in {sum(gen_s):.1f} s")

    metrics = {
        "kind": kind,
        "started_at": started_at,
        "finished_at": now(),
        "load_s": round(load_s, 1),
        "latency_s": [round(s, 1) for s in gen_s],
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    log(f"finished: {out}")


if __name__ == "__main__":
    main(sys.argv[1])
