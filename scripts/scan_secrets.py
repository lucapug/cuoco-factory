"""Scan a run folder (and optionally the repo) for things that look like keys
or tokens — the course lesson 4.4 scanner, capstone port.

    uv run python scripts/scan_secrets.py --run runs/<run_id> [--repo]

Writes <run>/secrets_scan.json and exits 1 on any hit. A hit is reported by
file, line, rule and a short fingerprint (the start of its sha256); the matched
value itself is never printed or written, so the report is safe to share.
A clean scan means none of these patterns matched; it does not prove the folder
holds no secret. `.env` and the bucket are out of scope by design.
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from pipeline import settings

MAX_BYTES = 50 * 1024 * 1024
RULES = [
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("aws_access_key_id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("openai_style_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("huggingface_token", re.compile(r"\bhf_[A-Za-z0-9]{30,}")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}")),
    ("slack_token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("nebius_style_key", re.compile(r"\bnapi_[A-Za-z0-9_-]{20,}")),
]
SKIP_DIRS = {".venv", "__pycache__", ".git", "mlflow", "artifacts"}


def scan(path: Path, hits: list) -> None:
    for f in sorted(path.rglob("*")):
        if not f.is_file() or f.suffix in {".png", ".jpg", ".wav", ".mp4"}:
            continue
        if f.name == ".env" or f.name.endswith(".token") or f.name.endswith(".token.*"):
            continue  # the designated secret store, gitignored: out of scope by design
            continue
        if any(part in SKIP_DIRS or part == "media" for part in f.parts):
            continue
        if f.stat().st_size > MAX_BYTES:
            continue
        try:
            text = f.read_text(errors="ignore")
        except (PermissionError, OSError):
            continue
        for line_no, line in enumerate(text.splitlines(), 1):
            for rule, pattern in RULES:
                if pattern.search(line):
                    digest = hashlib.sha256(pattern.search(line).group(0).encode()).hexdigest()[:12]
                    hits.append({"file": str(f), "line": line_no, "rule": rule, "fingerprint": digest})


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", required=True)
    parser.add_argument("--repo", action="store_true", help="also scan the tracked repo tree")
    args = parser.parse_args(argv)
    run_dir = Path(args.run) if Path(args.run).is_absolute() else settings.ROOT / args.run
    hits = []
    scan(run_dir, hits)
    if args.repo:
        scan(settings.ROOT, hits)
    report = {
        "scanned": datetime.now(timezone.utc).isoformat(),
        "targets": [str(run_dir)] + ([str(settings.ROOT)] if args.repo else []),
        "hits": hits,
    }
    out = run_dir / "secrets_scan.json"
    out.write_text(json.dumps(report, indent=1))
    for h in hits:
        print(f"HIT {h['rule']}: {h['file']}:{h['line']} fingerprint {h['fingerprint']}")
    print(f"written: {out} — {'CLEAN' if not hits else str(len(hits)) + ' hits'}")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
