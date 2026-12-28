"""Configuration and pins for the Il Cuoco pipeline.

Everything that must stay reproducible lives here as a pin: model ids and
revisions, image sizes, steps, seeds, the judge model. The numbers follow
docs/plan.md (section 3) and the casting pins (casting/anchor/SELECTION.md).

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

# --- Sana, the dish illustrator (docs/plan.md section 3) -------------------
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

# --- the judge (pinned: no fallback) --------------------------------------------
# The judge was chosen on data, not on habit: the director labelled 30 cases
# blind (2026-12-27) and a fresh hold-out of 27 (2026-12-28, docs/plan.md
# "The golden set"); GLM-5.3-Flash agreed 48.1% with the labels, Nemotron
# 74.1% — declared as "about 3 in 4" (the director's rounding of 2026-12-28).
# Nemotron is also ~5x faster and rides no 529 windows. GLM stays the PLANNER
# (pipeline/agent_utils.py). Licence: OpenMDW-1.1 (the model card).
JUDGE_MODEL = "nvidia/Nemotron-3.5-Super-VL"
# What a Token Factory model costs, USD per million tokens (input, output):
# the model card's list price, verified on the Token Factory console
# (2026-12-26/27). An estimate the batch's budget and cost per asset are
# computed with, not an invoice. TWO models, two price pairs: the judge is
# Nemotron (2026-12-28 decision), the planner is still GLM-5.3-Flash
# (nebius.com list price) — blending them would tax the planner at 3x.
LLM_PRICE_PER_M = (0.30, 0.90)  # the judge
PLANNER_PRICE_PER_M = (0.15, 0.50)  # the planner (GLM-5.3-Flash)

# --- GPU images (course Module 1/2) --------------------------------------------
SANA_ENDPOINT_IMAGE = "cr.eu-north1.nebius.cloud/e00gw2b7v3pxetvpy7/sana-serve:d315ae1"
WORKER_IMAGE = "docker.io/mnrozhkov/santa-worker:v0.1.0"  # Sana + Wan2.2 + Kokoro + ffmpeg

# --- the planned vs actual GPU (traced, never silent) --------------------------
# The plan targets L40S (gpu-l40s-a) for dish and voice. On 2026-12-09 L40S
# spot had no capacity in eu-north1, so the pipeline fell back to H100 spot;
# the substitution is recorded in the run's GPU events (gpu_tools.GPU_EVENTS),
# because a silent fallback is a hidden variable for reproducibility.
DISH_GPU_REQUESTED = "l40s"
DISH_GPU = "h100"

# --- the dish style (director's pivot of 2026-12-22: photorealistic everything) -------
# The brand was an illustrated scene with the dish in photographic materials
# ("deep", 2026-12-20) — but live runs showed Sana applying the illustration
# frame to everything, the dish included (glossy-plastic food, 2026-12-21/22).
# The director's call: photorealistic for the whole image, no painted scene.
# The planner no longer writes the dish prompt: pipeline/canon.py
# assembles it from this language and the record's component canon:
#   {STYLE_PREFIX}. The dish, component by component: {canon}. {SCENE_SUFFIX}
STYLE_PREFIX = (
    "photorealistic food photography for an Italian recipe series: every "
    "ingredient rendered with its true textures and materials in a real "
    "rustic Italian kitchen"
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
