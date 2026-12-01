#!/usr/bin/env python3
"""Casting leg 2: the same ten chef candidates from gpt-image-1 (OpenAI images API).

Same prompts, same manifest schema as ``casting_open.py`` so the two legs of
the casting A/B stay comparable. ``gpt-image-1`` exposes no seed: the frontier
leg is pinned by model + quality + prompt only, and the manifest records that.

Usage:
    python casting/casting_frontier.py                     # reads .env at the repo root
    python casting/casting_frontier.py --quality medium    # low | medium | high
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

GPT_IMAGE_MODEL = "gpt-image-1"
OPENAI_IMAGES_URL = "https://api.openai.com/v1/images/generations"

# Per-image list prices for 1024x1024, USD (openai.com/pricing, checked 2026-11-29;
# re-verify before running - image prices have moved several times).
QUALITY_PRICE_USD = {"low": 0.011, "medium": 0.042, "high": 0.167}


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


def post_with_retry(body: dict, api_key: str, attempts: int = 3) -> dict:
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    for attempt in range(attempts):
        req = urllib.request.Request(
            OPENAI_IMAGES_URL, headers=headers, data=json.dumps(body).encode()
        )
        try:
            with urllib.request.urlopen(req, timeout=300) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            detail = exc.read(300).decode(errors="replace") if exc.fp else ""
            retriable = exc.code == 429 or exc.code >= 500
            if retriable and attempt < attempts - 1:
                wait = 2 ** (attempt + 1)
                print(f"  HTTP {exc.code}, retrying in {wait} s ({detail.strip()})")
                time.sleep(wait)
                continue
            raise SystemExit(f"HTTP {exc.code} from images API: {detail}") from exc
    raise SystemExit("unreachable")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--candidates", default=str(Path(__file__).with_name("candidates.json")))
    parser.add_argument("--api-key", default=None, help="else .env / OPENAI_API_KEY")
    parser.add_argument("--quality", choices=sorted(QUALITY_PRICE_USD), default="medium")
    args = parser.parse_args()

    api_key = args.api_key or load_dotenv(ROOT / ".env").get("OPENAI_API_KEY") or ""
    if not api_key:
        sys.exit("Missing OPENAI_API_KEY: fill .env (see .env.example) or pass --api-key")

    brief = json.loads(Path(args.candidates).read_text())

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = ROOT / "casting" / "runs" / f"{run_id}-frontier"
    run_dir.mkdir(parents=True, exist_ok=False)

    records = []
    latencies: list[float] = []
    for candidate in brief["candidates"]:
        prompt = build_prompt(candidate, brief)
        body = {
            "model": GPT_IMAGE_MODEL,
            "prompt": prompt,
            "size": brief["settings"]["size"],
            "quality": args.quality,
            "n": 1,
        }
        start = time.perf_counter()
        payload = post_with_retry(body, api_key)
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
            "seed": None,  # gpt-image-1 exposes no seed
            "file": out.name,
            "bytes": len(png),
            "sha256": hashlib.sha256(png).hexdigest(),
            "latency_s": round(latency_s, 3),
        })
        print(f"{candidate['id']} {candidate['slug']:<24} {latency_s:6.2f} s")

    price_per_image = QUALITY_PRICE_USD[args.quality]
    manifest = {
        "schema_version": 1,
        "leg": "frontier",
        "run_id": run_id,
        "candidates_source": Path(args.candidates).name,
        "spec": {
            "model": GPT_IMAGE_MODEL,
            "quality": args.quality,
            "gpu": "OpenAI-managed",
            "seed": None,
            "reproducibility_note": "no seed parameter; pinned by model + quality + prompt",
        },
        "settings": {"size": brief["settings"]["size"], "quality": args.quality},
        "timing": {
            "ready_s": None,
            "median_gen_s": round(statistics.median(latencies), 3),
            "total_gen_s": round(sum(latencies), 2),
        },
        "cost": {
            "pricing_source": "openai.com/pricing, checked 2026-11-29 - re-verify before running",
            "price_per_image_usd": price_per_image,
            "run_usd": round(price_per_image * len(records), 4),
        },
        "candidates": records,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    print(f"\n{len(records)} candidates -> {run_dir}")
    print(
        f"median {statistics.median(latencies):.2f} s/image | "
        f"run cost ${price_per_image * len(records):.3f} (${price_per_image}/image, {args.quality})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
