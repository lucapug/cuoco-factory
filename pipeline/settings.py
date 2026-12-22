"""Configuration and pins for the Il Cuoco pipeline.

Everything that must stay reproducible lives here as a pin: model ids and
revisions, image sizes, steps, seeds, the judge model. The numbers follow
docs/proposal.md (section 3) and the casting pins (casting/anchor/SELECTION.md).

`.env` at the repo root provides NEBIUS_API_KEY (Token Factory + the nebius
CLI profile), BUCKET (the capstone Object Storage bucket, name only) and the
optional HF_TOKEN (authenticated Hugging Face downloads: faster Job cold
starts). The nebius CLI profile and the AWS CLI are set up as in the course
Module 1.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
RUNS_DIR = ROOT / "runs"  # what the runs write locally: the bucket's layout, cuoco/runs/<run_id>/
load_dotenv(ROOT / ".env", override=True)

# --- Sana, the dish illustrator (docs/proposal.md section 3) -------------------
SANA_MODEL = "Efficient-Large-Model/Sana_1600M_1024px_diffusers"
SANA_REVISION = "ac0da2ff55fbe434795be0dce883042e4d49e2fc"
DISH_SIZE = "1024x1024"
DISH_STEPS = 20
DISH_GUIDANCE = 4.5
DISH_SEED = 7  # the casting pin: same seed family as the anchor
# Options per dish batch: the same prompt rendered once per seed, DISH_SEED
# plus the option's index. A batch is a sample, not a single try — the same
# prompt and seed still render differently from one call to the next, so the
# choice among seeds is what raises the odds of a dish that passes.
DISH_OPTIONS = 8
# New dish batches per record before the record gives up (course: max_image_attempts=3)
MAX_DISH_BATCHES = 3
# Rule 1 of the factory: negations are ignored in the prompt, they live in
# negative_prompt. The brief and the prompts stay positive.
# TWO LAYERS: this global list carries only the series rules that hold for
# every recipe. Recipe-specific negatives (e.g. "pine branches" for the
# pinoli of 041 — Sana drew pine boughs) are the PLANNER's job, because only
# the record knows the dish: a global "almonds" would contradict the recipes
# that contain almonds. The two layers are joined in gpu_tools.generate_dish.
# The series rules, in order: text and signatures (Sana signs corners and
# letters props — the anti-signature tail of the style casting, 2026-12-20;
# negatives alone don't stop it, the options loop is the structural fix),
# no people (the nonna never enters a dish image: the hero is the dish),
# nothing edible outside the dish (director's rule of 2026-12-20).
# NO "photographic" here: the dish is rendered in photographic materials
# (director's intent, 2026-12-20) and that negative fights the style.
DISH_NEGATIVE_PROMPT = (
    "text, letters, numbers, signatures, watermarks, artist marks, logo, people, "
    "scattered food on the table, ingredients outside the plate"
)

# --- the voice (cast on 2026-12-11, see docs/voice-selection.md) ---------------------
# Production: Chatterbox Multilingual, cloned from the committed synthetic
# reference (Kokoro af_bella reading an English line — never a real person),
# theatrical exaggeration, tail-trimmed in-job. Kokoro stays the fallback model
# (male im_nicola — kept only as a plumbing test voice).
VOICE_MODEL = "chatterbox"
VOICE_EXAGGERATION = 0.8
# A pinned input of the pipeline rather than part of the package: the voice's identity
VOICE_REFERENCE = ROOT / "assets" / "voice" / "nonna-ref.wav"
KOKORO_MODEL = "hexgrad/Kokoro-82M"
KOKORO_VOICE = "im_nicola"
KOKORO_LANG_CODE = "i"

# --- the judge (the 2.2 model, pinned: no fallback) ----------------------------
JUDGE_MODEL = "zai-org/GLM-5.3-Flash"
# What a Token Factory model costs, USD per million tokens (input, output):
# the course's figure for its judge (lesson 3.3). An estimate the batch's
# budget and cost per asset are computed with, not an invoice.
LLM_PRICE_PER_M = (0.10, 0.30)

# --- GPU images (course Module 1/2) --------------------------------------------
SANA_ENDPOINT_IMAGE = "cr.eu-north1.nebius.cloud/e00gw2b7v3pxetvpy7/sana-serve:d315ae1"
WORKER_IMAGE = "docker.io/mnrozhkov/santa-worker:v0.1.0"  # Sana + Wan2.2 + Kokoro + ffmpeg

# --- the planned vs actual GPU (traced, never silent) --------------------------
# The proposal targets L40S (gpu-l40s-a) for dish and voice. On 2026-12-09 L40S
# spot had no capacity in eu-north1, so the pipeline fell back to H100 spot;
# the substitution is recorded in the run's GPU events (gpu_tools.GPU_EVENTS),
# because a silent fallback is a hidden variable for reproducibility.
DISH_GPU_REQUESTED = "l40s"
DISH_GPU = "h100"

# --- the dish style (director's verdict of 2026-12-20: "deep") -------------------------
# The brand: an illustrated scene with the dish rendered in photographic
# materials — real custard gloss, matte icing sugar, rough pasta surfaces —
# inside a softly painted kitchen that belongs to the cast anchor's world
# (casting/runs/20261130T155009Z-open), so the dishes and the nonna are one
# series. The planner no longer writes the dish prompt: pipeline/canon.py
# assembles it from this language and the record's component canon, in the
# shape tune v4 measured:
#   {STYLE_PREFIX}. The dish, component by component: {canon}. {SCENE_SUFFIX}
STYLE_PREFIX = (
    "hyper-detailed food illustration with photorealistic material "
    "rendering: every ingredient drawn with its true textures and colors "
    "inside a softly painted storybook scene"
)
SCENE_SUFFIX = (
    "on a rustic wooden table, a vintage Italian credenza and a few kitchen "
    "cabinets softly blurred in the background, warm morning light"
)

# --- environment ---------------------------------------------------------------
BUCKET = os.environ.get("BUCKET")
HF_TOKEN = os.environ.get("HF_TOKEN")
NEBIUS_API_KEY = os.environ.get("NEBIUS_API_KEY")


def require_env(*names: str) -> None:
    """Stop if an environment variable is missing, saying what it is for."""
    what = {
        "NEBIUS_API_KEY": "Token Factory (planner, judge) — live mode",
        "BUCKET": "Object Storage bucket for Job volumes and traces",
        "HF_TOKEN": "optional: authenticated HF downloads (faster cold starts)",
    }
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        details = ", ".join(f"{n} ({what.get(n, 'see .env.example')})" for n in missing)
        sys.exit(f"Missing environment variables: {details}")
