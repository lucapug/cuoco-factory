"""Voice casting: one line, three candidates, one listening session.

Runs three isolated spot Jobs for recipe 041's voice line and copies the WAVs
back for the user's ears — the judge can't replace a human ear here:

  1. kokoro     — the current pipeline voice (im_nicola), three variants:
                  baseline, speed 1.15, comma-paused
  2. chatterbox — ResembleAI/chatterbox-multilingual, MIT: default voice in
                  Italian, two takes (default + exaggeration 0.8)
  (xtts dropped: Coqui TTS needs Python <3.11, the worker runs 3.12, and its
  CPML license doesn't fit the MIT project)

    .venv/bin/python -m pipeline.voice_casting
"""

import json
import wave
from datetime import datetime, timezone
from pathlib import Path

import nebius_serverless as ns

from pipeline import settings
from pipeline.gpu_utils import delete_unfinished_jobs, nebius, s3

VOICE_LINE = "La nonna non sbaglia mai!"
PIPELINE_DIR = Path(__file__).resolve().parent

CANDIDATES = [
    {
        "name": "kokoro",
        "script": PIPELINE_DIR / "job_gen.py",
        "request": {
            "kind": "speech",
            "lang_code": settings.KOKORO_LANG_CODE,
            "voice": settings.KOKORO_VOICE,
            "variants": [
                {"text": VOICE_LINE, "speed": 1.0},
                {"text": VOICE_LINE, "speed": 1.15},
                {"text": "La nonna, non sbaglia, mai!", "speed": 1.0},
            ],
        },
        "outputs": ["voice-0-0.wav", "voice-1-0.wav", "voice-2-0.wav"],
    },
    {
        "name": "chatterbox",
        "script": PIPELINE_DIR / "voice" / "openweights_tts.py",
        "request": {"model": "chatterbox", "text": VOICE_LINE},
        "outputs": ["voice-0.wav", "voice-1.wav"],
    },
    {
        # female + older-sounding takes, cloned from synthetic female references;
        # raw and tail-trimmed twins for the breath-artifact A/B
        "name": "chatterbox-f",
        "script": PIPELINE_DIR / "voice" / "openweights_tts.py",
        "request": {"model": "chatterbox-f", "text": VOICE_LINE},
        "recursive": True,
        "outputs": [],
    },
]


def run_candidate(candidate: dict, run_id: str, out_dir: Path) -> dict:
    """One isolated Job: inject the script + request, wait, copy the WAVs back."""
    name = f"cast-{candidate['name']}-{datetime.now():%Y%m%d-%H%M%S}"
    remote = f"cuoco/casting/voice/{run_id}/{candidate['name']}"
    request = candidate["request"] | {"out": f"/data/{remote}"}
    local_request = out_dir / f"{candidate['name']}-request.json"
    local_request.write_text(json.dumps(request))

    jobs = []
    try:
        job = ns.Job(
            name=name,
            image=settings.WORKER_IMAGE,
            command=["python", f"/job/{candidate['script'].name}", "/job/request.json"],
            gpu="h100",
            pricing="spot",
            timeout="30m",  # the pip installs and model downloads want room
            disk="500Gi",
            volumes=[f"s3://{settings.BUCKET}:/data"],
            env={"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {},
            inject_files=[
                f"{candidate['script'].resolve()}:/job/{candidate['script'].name}",
                f"{local_request.resolve()}:/job/request.json",
            ],
        ).create()
        jobs.append(job)
        job.wait()
        result = {"job": job.id, "status": job.status, "wavs": []}
        if job.status == "COMPLETED":
            if candidate.get("recursive"):
                # variable outputs (reference-dependent takes): copy everything back
                local_dir = out_dir / candidate["name"]
                s3("cp", f"s3://{settings.BUCKET}/{remote}/", f"{local_dir}/", "--recursive")
                for wav in sorted(local_dir.glob("*.wav")):
                    with wave.open(str(wav), "rb") as f:
                        result["wavs"].append(
                            {
                                "file": f"{candidate['name']}/{wav.name}",
                                "duration_s": round(f.getnframes() / f.getframerate(), 2),
                            }
                        )
            else:
                for wav in candidate["outputs"]:
                    local = out_dir / f"{candidate['name']}-{wav}"
                    try:
                        s3("cp", f"s3://{settings.BUCKET}/{remote}/{wav}", str(local))
                        with wave.open(str(local), "rb") as f:
                            result["wavs"].append(
                                {"file": local.name, "duration_s": round(f.getnframes() / f.getframerate(), 2)}
                            )
                    except Exception as e:  # a missing output shouldn't kill the casting
                        result["wavs"].append({"file": local.name, "error": str(e)[:120]})
        return result
    except Exception as e:
        return {"job": None, "status": f"error: {str(e)[:160]}", "wavs": []}
    finally:
        delete_unfinished_jobs([job.id for job in jobs])


def main(only: str | None = None) -> None:
    settings.require_env("NEBIUS_API_KEY", "BUCKET")
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
    out_dir = ROOT_DIR / "pipeline" / "runs" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"voice casting, run_id {run_id}: one line, three candidates\n{VOICE_LINE!r}\n")

    chosen = [c for c in CANDIDATES if not only or c["name"] in only.split(",")]
    summary = {"run_id": run_id, "line": VOICE_LINE, "candidates": []}
    for candidate in chosen:
        print(f"--- {candidate['name']} ---")
        result = run_candidate(candidate, run_id, out_dir)
        result["name"] = candidate["name"]
        summary["candidates"].append(result)
        print(f"{candidate['name']}: {result['status']}")
        for wav in result["wavs"]:
            print(f"    {wav}")

    (out_dir / "cast.json").write_text(json.dumps(summary, indent=2))
    print("\nlisten to the WAVs in:")
    for result in summary["candidates"]:
        for wav in result["wavs"]:
            if "file" in wav and "error" not in wav:
                print(f"  {out_dir / wav['file']}")


ROOT_DIR = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", help="comma-separated candidate names (e.g. chatterbox,xtts)")
    main(parser.parse_args().only)
