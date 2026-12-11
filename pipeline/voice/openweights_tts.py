"""Voice-casting job for the open-weight TTS candidate (chatterbox).

Injected into a Nebius Job and run as `python /job/openweights_tts.py /job/request.json`.
Request: {"model": "chatterbox", "text": "...", "out": "/data/..."}.

The model gets its own venv (its torch pins must not fight the worker's),
installed with per-step timeouts so a hanging pip can't eat the Job's hour.

- chatterbox: ResembleAI/chatterbox-multilingual, MIT — the capstone-clean
  candidate. Default voice (no audio prompt: the cast stays synthetic), two
  takes with different exaggeration. XTTS-v2 was dropped from the casting:
  Coqui's TTS package requires Python <3.11 (dead on the worker's 3.12) and
  its CPML license was a poor fit for an MIT project anyway.
"""

import json
import os
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np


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


def generate_chatterbox(text: str, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)  # torchaudio.save doesn't create dirs
    # setuptools<81: chatterbox's watermarker (perth) imports pkg_resources,
    # which setuptools >=81 removed — the import then silently becomes None
    # and chatterbox crashes calling it. (Verified locally on 2026-12-09.)
    py = fresh_venv("cb", ["setuptools<81", "chatterbox-tts"])
    # The multilingual class lives in chatterbox.mtl_tts (PyPI 0.1.7); the
    # default voice (no audio_prompt_path) keeps the cast synthetic. Two
    # takes: the default, and a more exaggerated one for expressiveness.
    run_python(
        py,
        f"""
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
wav = model.generate({text!r}, "it")
import sys; sys.path.insert(0, "/job")
from openweights_tts import save_wav
save_wav(wav, {str(out / 'voice-0.wav')!r}, sample_rate=model.sr)
wav = model.generate({text!r}, "it", exaggeration=0.8)
save_wav(wav, {str(out / 'voice-1.wav')!r}, sample_rate=model.sr)
print("chatterbox wavs written", flush=True)
""",
        timeout_s=1500,
    )


def generate_xtts(text: str, out: Path) -> None:
    raise RuntimeError(
        "xtts dropped from the casting: Coqui TTS needs Python <3.11 "
        "(the worker runs 3.12) and its CPML license doesn't fit an MIT project"
    )


def main(request_path: str) -> None:
    request = json.loads(Path(request_path).read_text())
    out = Path(request["out"])
    out.mkdir(parents=True, exist_ok=True)
    text = request["text"]
    started = time.monotonic()
    if request["model"] == "chatterbox":
        generate_chatterbox(text, out)  # the candidate writes voice-0.wav/1.wav inside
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
