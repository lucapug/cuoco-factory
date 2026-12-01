#!/usr/bin/env python3
"""Casting leg 2: the same chef candidates from the OpenAI images API (closed frontier).

Same prompts, same manifest schema as ``casting_open.py`` so the two legs of
the casting A/B stay comparable. Drift note (2026-12-01): ``gpt-image-1`` was
RETIRED from the API ("does not exist"); the frontier leg moved to the current
mainline flagship ``gpt-image-2.6-sunburst``. The model is a ``--model`` knob:
``GET /v1/models`` filtered on "image" lists what a key can actually reach.
Image-model pricing is token-based and third-party calculators disagree on the
2.6 rate, so the manifest records the API-reported ``usage`` tokens per call;
the final euro figure comes from OpenAI Billing, not from a table.

Usage:
    python casting/casting_frontier.py                     # reads .env at the repo root
    python casting/casting_frontier.py --quality medium    # low | medium | high
    python casting/casting_frontier.py --model gpt-image-2.5-sunburst-2026-09-08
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

# Frontier flagship as of 2026-12-01 (gpt-image-1 retired). Prefer a dated
# snapshot id when one exists for the chosen model (see /v1/models).
DEFAULT_MODEL = "gpt-image-2.6-sunburst"
OPENAI_IMAGES_URL = "https://api.openai.com/v1/images/generations"

# Fallback estimates only - the measured truth is `usage` (tokens) + Billing.
# gpt-image-1 list prices per 1024x1024 image (retired model, kept for history).
# gpt-image-2.6: token counts ~4x gpt-image-2.5; calculators conflict on the
# rate, so treat these as order-of-magnitude until Billing confirms.
PRICE_TABLE_USD = {
    "gpt-image-1": {"low": 0.011, "medium": 0.042, "high": 0.167},
    "gpt-image-2.6-sunburst": {"low": 0.025, "medium": 0.05, "high": 0.21},
    "gpt-image-2.5-sunburst": {"low": 0.006, "medium": 0.013, "high": 0.053},
}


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
    parser.add_argument("--quality", choices=sorted({"low", "medium", "high"}), default="medium")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="any image model the key can reach")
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
    usage_totals: dict[str, int] = {}
    for candidate in brief["candidates"]:
        prompt = build_prompt(candidate, brief)
        body = {
            "model": args.model,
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

        usage = payload.get("usage") or {}
        for key in ("input_tokens", "output_tokens", "total_tokens"):
            if isinstance(usage.get(key), int):
                usage_totals[key] = usage_totals.get(key, 0) + usage[key]

        latencies.append(latency_s)
        records.append({
            "id": candidate["id"],
            "slug": candidate["slug"],
            "prompt": prompt,
            "seed": None,  # gpt-image models expose no seed
            "file": out.name,
            "bytes": len(png),
            "sha256": hashlib.sha256(png).hexdigest(),
            "latency_s": round(latency_s, 3),
            "usage_tokens": {k: usage[k] for k in ("input_tokens", "output_tokens", "total_tokens") if k in usage} or None,
        })
        tok = usage.get("total_tokens", "?")
        print(f"{candidate['id']} {candidate['slug']:<28} {latency_s:6.2f} s  tokens={tok}")

    est_per_image = PRICE_TABLE_USD.get(args.model, {}).get(args.quality)
    manifest = {
        "schema_version": 1,
        "leg": "frontier",
        "run_id": run_id,
        "candidates_source": Path(args.candidates).name,
        "spec": {
            "model": args.model,
            "quality": args.quality,
            "gpu": "OpenAI-managed",
            "seed": None,
            "reproducibility_note": (
                "no seed parameter; pinned by model + quality + prompt. "
                "Drift 2026-12-01: documented gpt-image-1 retired from the API, "
                "successor chosen from GET /v1/models; a dated snapshot id "
                "(e.g. gpt-image-2.5-sunburst-2026-09-08) is the pinnable option "
                "when one exists for the chosen model."
            ),
        },
        "settings": {"size": brief["settings"]["size"], "quality": args.quality},
        "timing": {
            "ready_s": None,
            "median_gen_s": round(statistics.median(latencies), 3),
            "total_gen_s": round(sum(latencies), 2),
        },
        "cost": {
            "pricing_source": (
                "token-based; third-party calculators conflict on the 2.6 rate "
                "(checked 2026-12-01) - ESTIMATE ONLY. Final figure = OpenAI "
                "Billing page after the run; usage tokens recorded below are "
                "the API-reported ground truth."
            ),
            "estimate_per_image_usd": est_per_image,
            "estimate_run_usd": round(est_per_image * len(records), 4) if est_per_image else None,
            "usage_tokens_totals": usage_totals or None,
        },
        "candidates": records,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    est_txt = f"${est_per_image * len(records):.3f} (est.)" if est_per_image else "n/a"
    print(f"\n{len(records)} candidates -> {run_dir}")
    print(
        f"median {statistics.median(latencies):.2f} s/image | "
        f"run cost ~{est_txt} | tokens {usage_totals.get('total_tokens', 'n/a')} - verify in Billing"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
