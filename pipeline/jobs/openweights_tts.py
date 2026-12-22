"""Voice-casting job for the open-weight TTS candidate (chatterbox).

Injected into a Nebius Job and run as `python /job/openweights_tts.py /job/request.json`.
One record:  {"model": "chatterbox", "text": "...", "out": "/data/..."}.
A group:     {"model": "chatterbox", "lines": [{"id": "041", "text": "..."}, ...], "out": "/data/..."}
             — one model load for the whole group (the batch's voice wave).

The model gets its own venv (its torch pins must not fight the worker's),
installed with per-step timeouts so a hanging pip can't eat the Job's hour.

- chatterbox: ResembleAI/chatterbox-multilingual, MIT — the capstone-clean
  candidate. Default voice (no audio prompt: the cast stays synthetic), two
  takes with different exaggeration. XTTS-v2 was dropped from the casting:
  Coqui's TTS package requires Python <3.11 (dead on the worker's 3.12) and
  its CPML license was a poor fit for an MIT project anyway.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import wave
from pathlib import Path

try:
    import numpy as np
except ImportError:  # driver-side imports (tests) need no numpy: np runs in the Job's venv
    np = None


def log(message: str) -> None:
    print(message, flush=True)


def run(cmd: list[str], timeout_s: int = 900, env: dict | None = None) -> None:
    log(f"$ {' '.join(cmd[:6])}...")
    result = subprocess.run(cmd, timeout=timeout_s, env=env, capture_output=True, text=True)
    tail = (result.stdout[-500:] + result.stderr[-500:]) if result.returncode else ""
    if result.returncode:
        raise RuntimeError(f"step failed ({result.returncode}): {tail}")


def fresh_venv(name: str, packages: list[str]) -> str:
    """A venv with pip, on a worker image that lacks python3-venv: create it
    --without-pip (skips the failing ensurepip) and bootstrap pip from get-pip.py."""
    venv_dir = f"/tmp/{name}"
    run([sys.executable, "-m", "venv", "--without-pip", venv_dir])
    get_pip = "/tmp/get-pip.py"
    run(
        [
            sys.executable,
            "-c",
            "import urllib.request; urllib.request.urlretrieve"
            "('https://bootstrap.pypa.io/get-pip.py', '/tmp/get-pip.py')",
        ]
    )
    run([f"{venv_dir}/bin/python", get_pip, "--quiet"])
    run([f"{venv_dir}/bin/pip", "install", "--quiet", *packages], timeout_s=1200)
    return f"{venv_dir}/bin/python"


def run_python(python: str, code: str, timeout_s: int = 1200) -> None:
    run([python, "-c", code], timeout_s=timeout_s)


def save_wav(audio, path: Path, sample_rate: int = 24000) -> None:
    if hasattr(audio, "detach"):  # torch tensor, maybe on CUDA
        audio = audio.detach().cpu()
    samples = audio.numpy() if hasattr(audio, "numpy") else np.asarray(audio)
    samples = np.nan_to_num(samples, nan=0.0)
    samples = np.clip(samples, -1.0, 1.0)
    pcm = (samples * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(pcm.tobytes())


def synthetic_reference(path: Path) -> None:
    """A warm reference timbre, generated (never a real person's voice)."""
    from kokoro import KPipeline

    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    audio = next(pipeline("Hello! I am your grandmother, and dinner is ready.", voice="af_heart")).audio
    save_wav(audio, path)


def trim_tail(samples: np.ndarray, rate: int, pad_s: float = 0.15, thr_frac: float = 0.15) -> np.ndarray:
    """Cut the generated tail beyond the spoken text (the 'breath'): everything
    after the last 50 ms window above a small energy threshold, keeping a pad."""
    win = rate // 20
    rms = [np.sqrt(np.mean((samples[i:i + win] / 32767.0) ** 2)) for i in range(0, len(samples), win)]
    threshold = (max(rms) if rms else 1.0) * thr_frac
    last = max((i for i, value in enumerate(rms) if value > threshold), default=0)
    keep = min(len(samples), (last + 1) * win + int(pad_s * rate))
    return samples[:keep]


def list_kokoro_voices() -> list[str]:
    """Ground truth on the available voices: which Italian ones exist?"""
    from huggingface_hub import list_repo_files

    voices = [
        f.split("/")[1].removesuffix(".pt")
        for f in list_repo_files("hexgrad/Kokoro-82M", repo_type="model")
        if f.startswith("voices/")
    ]
    log(f"kokoro voices: {sorted(voices)}")
    return voices


def generate_chatterbox_f(text: str, out: Path) -> None:
    """Female, older-sounding takes: clone a synthetic female reference timbre
    (Kokoro's warm female voices — the character's timbre stays designed, never
    a real person), Italian language, keep the theatricality, and write both the
    RAW and the tail-trimmed version so the breath artifact can be A/B'd."""
    out.mkdir(parents=True, exist_ok=True)
    italians = [v for v in list_kokoro_voices() if v.startswith("if_")]
    log(f"italian female voices: {italians or 'NONE — cloning from af_ female voices'}")

    from kokoro import KPipeline

    ref_specs = ([(v, "i") for v in italians[:2]] + [("af_heart", "a"), ("af_bella", "a")])[:3]
    pipeline_cache: dict[str, KPipeline] = {}
    references = []
    for voice, lang in ref_specs:
        pipe = pipeline_cache.setdefault(
            lang, KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
        )
        line = text if lang == "i" else "Hello! I am your grandmother, and dinner is almost ready."
        ref = out / f"ref-{voice}.wav"
        save_wav(next(pipe(line, voice=voice)).audio, ref)
        references.append(str(ref))

    py = fresh_venv("cb", ["setuptools<81", "chatterbox-tts"])
    refs_json = json.dumps(references)
    run_python(
        py,
        f"""
import sys, json, wave
sys.path.insert(0, "/job")
from openweights_tts import save_wav, trim_tail
import numpy as np
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")  # loaded once
for i, ref in enumerate(json.loads({refs_json!r})):
    for ex in (0.6, 0.8):
        name = "voice-{{i}}-ex{{ex}}".format(i=i, ex=ex)
        wav = model.generate({text!r}, "it", audio_prompt_path=ref, exaggeration=ex)
        raw = {str(out)!r} + "/{{name}}-raw.wav".format(name=name)
        save_wav(wav, raw, sample_rate=model.sr)
        # the trimmed twin, for the breath A/B
        with wave.open(raw, "rb") as f:
            rate = f.getframerate()
            samples = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16)
        trimmed = trim_tail(samples.astype(np.float32), rate)
        with wave.open({str(out)!r} + "/{{name}}-trim.wav".format(name=name), "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate)
            f.writeframes(trimmed.astype(np.int16).tobytes())
        print("take " + name + " written", flush=True)
""",
        timeout_s=1500,
    )


def read_samples(path: str) -> tuple[int, np.ndarray]:
    """(rate, samples) as float32 in [-1, 1] — save_wav's expected scale.
    (Unnormalized int16 re-saved through save_wav saturates the whole file.)"""
    with wave.open(path, "rb") as f:
        return (
            f.getframerate(),
            np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype("float32")
            / 32767.0,
        )


def generate_chatterbox(
    text: str,
    out: Path,
    reference: str | None = None,
    exaggeration: float = 0.8,
    trim: bool = True,
) -> None:
    """One production take, or the casting takes when no reference is given.

    reference: a WAV path inside the job (the committed synthetic timbre,
    injected by the driver); None uses chatterbox's default voice (casting).
    trim: also write the tail-trimmed twin (`voice-0-trim.wav`) — the vocoder
    keeps generating past the text end, and the trimmed take is production.
    """
    out.mkdir(parents=True, exist_ok=True)  # save_wav doesn't create dirs
    # setuptools<81: chatterbox's watermarker (perth) imports pkg_resources,
    # which setuptools >=81 removed — the import then silently becomes None
    # and chatterbox crashes calling it. (Verified locally on 2026-12-09.)
    py = fresh_venv("cb", ["setuptools<81", "chatterbox-tts"])
    prompt = repr(reference) if reference else "None"
    run_python(
        py,
        f"""
import sys; sys.path.insert(0, "/job")
from openweights_tts import save_wav, read_samples, trim_tail
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
wav = model.generate({text!r}, "it", audio_prompt_path={prompt}, exaggeration={exaggeration})
save_wav(wav, {str(out / 'voice-0.wav')!r}, sample_rate=model.sr)
rate, samples = read_samples({str(out / 'voice-0.wav')!r})
save_wav(trim_tail(samples, rate), {str(out / 'voice-0-trim.wav')!r}, sample_rate=rate)
print("chatterbox wavs written", flush=True)
""",
        timeout_s=1500,
    )


def generate_chatterbox_many(
    lines: list[dict],
    out: Path,
    reference: str,
    exaggeration: float = 0.8,
) -> dict:
    """A GROUP of lines in one Job: the model is loaded once.

    The cost of a voice Job is its start — the venv, the install, the model
    load — not its lines (about 2 s each). One line or fifty cost the same to
    start, so the batch speaks its records in groups (director's rule of
    2026-12-21: voice clips are made in parallel over a group of instances,
    to save money). Each line gets its raw and its tail-trimmed take,
    `<id>.wav` and `<id>-trim.wav`. Returns the metrics.
    """
    out.mkdir(parents=True, exist_ok=True)
    py = fresh_venv("cb", ["setuptools<81", "chatterbox-tts"])
    lines_json = json.dumps([(line["id"], line["text"]) for line in lines])
    run_python(
        py,
        f"""
import sys, json, time; sys.path.insert(0, "/job")
from openweights_tts import save_wav, read_samples, trim_tail
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")  # loaded once for the group
latency = {{}}
for line_id, text in json.loads({lines_json!r}):
    started = time.monotonic()
    wav = model.generate(text, "it", audio_prompt_path={reference!r}, exaggeration={exaggeration})
    raw = f"{out}/{{line_id}}.wav"
    save_wav(wav, raw, sample_rate=model.sr)
    rate, samples = read_samples(raw)
    save_wav(trim_tail(samples, rate), f"{out}/{{line_id}}-trim.wav", sample_rate=rate)
    latency[line_id] = round(time.monotonic() - started, 2)
    print("line " + line_id + " written", flush=True)
with open({str(out / "latency.json")!r}, "w") as fh:
    fh.write(json.dumps(latency, indent=2))
print("chatterbox group done", flush=True)
""",
        timeout_s=1500 + 60 * len(lines),
    )
    return json.loads((out / "latency.json").read_text())


def generate_xtts(text: str, out: Path) -> None:
    raise RuntimeError(
        "xtts dropped from the casting: Coqui TTS needs Python <3.11 "
        "(the worker runs 3.12) and its CPML license doesn't fit an MIT project"
    )


def main(request_path: str) -> None:
    request = json.loads(Path(request_path).read_text())
    out = Path(request["out"])
    out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    if request.get("lines"):  # a group of lines: {"model": "chatterbox", "lines": [{"id", "text"}], ...}
        latency = generate_chatterbox_many(
            request["lines"],
            out,
            reference=request["reference"],
            exaggeration=request.get("exaggeration", 0.8),
        )
        metrics = {
            "model": request["model"],
            "lines": len(latency),
            "seconds": round(time.monotonic() - started, 1),
            "latency_s": latency,
        }
        (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
        log(f"done: {len(latency)} lines in {metrics['seconds']} s")
        return
    text = request["text"]
    if request["model"] == "chatterbox":
        generate_chatterbox(
            text,
            out,
            reference=request.get("reference"),
            exaggeration=request.get("exaggeration", 0.8),
            trim=request.get("trim", True),
        )  # production: voice-0.wav + voice-0-trim.wav
    elif request["model"] == "chatterbox-f":
        generate_chatterbox_f(text, out)
    elif request["model"] == "xtts":
        generate_xtts(text, out / "voice-0.wav")
    else:
        raise ValueError(f"unknown model: {request['model']}")
    metrics = {
        "model": request["model"],
        "seconds": round(time.monotonic() - started, 1),
        "finished": str(out / "voice-0.wav"),
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    log(f"done: {metrics}")


if __name__ == "__main__":
    main(sys.argv[1])
