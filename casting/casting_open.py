#!/usr/bin/env python3
"""Casting leg 1: ten chef candidates from Sana on a Nebius Serverless AI Endpoint.

Same 10 prompts as ``casting_frontier.py`` so the open and frontier legs are
comparable. One run = one Endpoint startup, one model load, ten generations.
Every run writes PNGs plus a ``manifest.json`` (prompt, model pin, latency,
sha256, cost with the N=1000 projection), so the casting is reproducible and
auditable.

Usage:
    python casting/casting_open.py                          # reads .env at the repo root
    python casting/casting_open.py --price-per-hour 0.9     # the spot price you actually pay
    python casting/casting_open.py --measure-ready          # poll /v1/models and record ready_s
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Pins, identical to the course Module 1 spec (01-consistent.../code/models.py).
SANA_MODEL = "Efficient-Large-Model/Sana_1600M_1024px_diffusers"
SANA_REVISION = "ac0da2ff55fbe434795be0dce883042e4d49e2fc"
SANA_VARIANT = "fp16"
GPU = "L40S"

# gpu-l40s-a regular price (Nebius prices, eu-north1; course measurement 2026-11-02).
# Override with --price-per-hour: spot prices change every 15 minutes.
DEFAULT_PRICE_PER_HOUR = 1.5484


def load_dotenv(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip("'\"")
    return values


def build_prompt(candidate: dict, brief: dict) -> str:
    framing = brief.get("framing", "full body portrait")
    return (
        f"{brief['style_prefix']}, {framing}, {candidate['chef']}, "
        f"{candidate['pose']}, {brief['scene_suffix']}"
    )


def request_json(
    base: str, token: str, route: str, body: dict | None, timeout: int
) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        base.rstrip("/") + route,
        headers=headers,
        data=None if body is None else json.dumps(body).encode(),
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.load(response)


def measure_ready(base: str, token: str, deadline_s: int = 600) -> float:
    """Seconds until /v1/models returns a non-empty list (RUNNING alone is not ready)."""
    start = time.perf_counter()
    deadline = start + deadline_s
    last_error: str | None = None
    while time.perf_counter() < deadline:
        try:
            data = request_json(base, token, "/v1/models", None, timeout=30)
            if isinstance(data, dict) and isinstance(data.get("data"), list) and data["data"]:
                return time.perf_counter() - start
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            last_error = repr(exc)
        time.sleep(2)
    raise TimeoutError(f"Endpoint not ready within {deadline_s}s (last error: {last_error})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--candidates", default=str(Path(__file__).with_name("candidates.json")))
    parser.add_argument("--base-url", default=None, help="Endpoint https URL (else .env / SANA_BASE_URL)")
    parser.add_argument("--token", default=None, help="Endpoint token (else .env / SANA_TOKEN)")
    parser.add_argument("--price-per-hour", type=float, default=DEFAULT_PRICE_PER_HOUR)
    parser.add_argument("--measure-ready", action="store_true", help="poll readiness and record ready_s")
    args = parser.parse_args()

    env = load_dotenv(ROOT / ".env")
    base = args.base_url or env.get("SANA_BASE_URL") or env.get("BASE_URL") or ""
    token = args.token or env.get("SANA_TOKEN") or env.get("BASE_TOKEN") or env.get("TOKEN") or ""
    if not base.startswith("https://") or not token:
        sys.exit("Missing SANA_BASE_URL / SANA_TOKEN: fill .env (see .env.example) or pass --base-url/--token")
    base = base.strip().rstrip("/").removesuffix("/v1")

    brief = json.loads(Path(args.candidates).read_text())
    settings = brief["settings"]

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = ROOT / "casting" / "runs" / f"{run_id}-open"
    run_dir.mkdir(parents=True, exist_ok=False)

    ready_s = measure_ready(base, token) if args.measure_ready else None
    if ready_s is not None:
        print(f"Endpoint ready in {ready_s:.1f} s")

    rate = args.price_per_hour / 3600.0
    records = []
    latencies: list[float] = []
    for candidate in brief["candidates"]:
        prompt = build_prompt(candidate, brief)
        body = {
            "model": SANA_MODEL,
            "prompt": prompt,
            "size": settings["size"],
            "n": 1,
            "response_format": "b64_json",
            "num_inference_steps": settings["num_inference_steps"],
            "guidance_scale": settings["guidance_scale"],
            "seed": settings["seed"],
        }
        start = time.perf_counter()
        payload = request_json(base, token, "/v1/images/generations", body, timeout=300)
        latency_s = time.perf_counter() - start

        png = base64.b64decode(payload["data"][0]["b64_json"], validate=True)
        if not png.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"{candidate['id']}: expected a PNG response")
        out = run_dir / f"{candidate['slug']}.png"
        out.write_bytes(png)

        latencies.append(latency_s)
        records.append({
            "id": candidate["id"],
            "slug": candidate["slug"],
            "prompt": prompt,
            "seed": settings["seed"],
            "file": out.name,
            "bytes": len(png),
            "sha256": hashlib.sha256(png).hexdigest(),
            "latency_s": round(latency_s, 3),
        })
        print(f"{candidate['id']} {candidate['slug']:<24} {latency_s:6.2f} s")

    t_gen = statistics.median(latencies)
    marginal = rate * t_gen
    fixed = rate * ready_s if ready_s is not None else None
    projection = {
        f"n{n}": round(marginal + (fixed / n if fixed is not None else 0.0), 4)
        for n in (1, 10, 100, 1000)
    }
    manifest = {
        "schema_version": 1,
        "leg": "open",
        "run_id": run_id,
        "candidates_source": Path(args.candidates).name,
        "spec": {
            "model": SANA_MODEL,
            "revision": SANA_REVISION,
            "variant": SANA_VARIANT,
            "gpu": GPU,
        },
        "settings": settings,
        "timing": {
            "ready_s": None if ready_s is None else round(ready_s, 2),
            "median_gen_s": round(t_gen, 3),
            "total_gen_s": round(sum(latencies), 2),
        },
        "cost": {
            "price_per_hour": args.price_per_hour,
            "rate_per_s": round(rate, 7),
            "marginal_usd": round(marginal, 5),
            "fixed_usd": None if fixed is None else round(fixed, 5),
            "projected_usd_per_asset": projection,
            "run_gpu_usd": round(rate * ((ready_s or 0.0) + sum(latencies)), 4),
        },
        "candidates": records,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    print(f"\n{len(records)} candidates -> {run_dir}")
    print(f"median {t_gen:.2f} s/asset | marginal ${marginal:.4f} | projected per asset: {projection}")
    if fixed is None:
        print("fixed F not measured (rerun with --measure-ready on a cold Endpoint for F)")
    else:
        print(f"fixed F ${fixed:.4f} (ready_s={ready_s:.1f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
