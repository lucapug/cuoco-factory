# pipeline — one recipe, end to end

The per-recipe factory. One run takes one row of `data/recipes_100.csv` and
produces a dish illustration and the recipe's spoken line, judged before it
counts, with its captions. This is the capstone's Module 2 layer: an agent
with GPU tools, a separate judge in the loop, a per-run ledger (the Card),
and a per-run trace (costs, verdicts, pins) in the bucket.

## Run it

```bash
uv sync                                        # once: .venv + uv.lock
.venv/bin/python -m pipeline.test_gates        # offline: the gates, no LLM
.venv/bin/python -m pipeline.test_dish_options # offline: the dish options
.venv/bin/python -m pipeline.test_captions     # offline: the captions
.venv/bin/python -m pipeline.run_041           # dry: the flow, no cost
.venv/bin/python -m pipeline.run_041 --live    # real GPUs (a few cents)
```

Live mode needs `.env` at the repo root: `NEBIUS_API_KEY` (Token Factory, for
the planner and the judge), `BUCKET` (the capstone Object Storage bucket,
name only), optional `HF_TOKEN` (authenticated HF downloads, faster Job cold
starts). The `nebius` CLI profile and the AWS CLI come from the course
Module 1 setup.

## Pins

| What | Value |
|---|---|
| Dish model | `Efficient-Large-Model/Sana_1600M_1024px_diffusers` @ `ac0da2ff55fbe434795be0dce883042e4d49e2fc` |
| Dish render | 1024x1024, 20 steps, guidance 4.5. One batch = 8 options: the same prompt at seeds 7–14 (`DISH_SEED` + the option's index); at most 3 batches per run |
| Voice model | Chatterbox Multilingual, cloned from the committed synthetic reference `pipeline/voice/references/nonna-ref.wav` (exaggeration 0.8, tail-trimmed); Kokoro `im_nicola` as the fallback — see `voice/VOICE-SELECTION.md` |
| Judge | `zai-org/GLM-5.3-Flash` on Nebius Token Factory, pinned, no fallback |
| Dish GPU | H100 spot (Endpoint) · Voice GPU | H100 spot (Job, `santa-worker` image). The proposal targets L40S, which had no spot capacity on 2026-12-09: the substitution is in the trace's `gpu_events` |
| Bucket layout | `cuoco/runs/<run_id>/` — trace.json + assets |

Negations never go in the prompts (Sana ignores them): they live in
`negative_prompt`, in two layers — the series rules in `settings.py`
(`text, letters, watermark, logo, people, photographic`) and, per record, the
dish's likely confusions, written by the planner.

## Design (Module 2 patterns)

- **`agent.py`** — `media_agent`, one run per recipe: `plan_recipe` (agent
  delegation to the planner sub-agent, once per card) → `start_dish_endpoint`
  / `generate_dish` / `stop_dish_endpoint` (the agent owns its Endpoint) →
  `review_dish` (the judge as a tool) → `generate_voice` (a spot Job, gated in
  plain code: no dish PASS, no voice).
- **Dish options** (lesson 2.3) — a dish is a sample, not a single try: one
  `generate_dish` call renders the same prompt at 8 seeds, because the same
  prompt and seed still render differently from one call to the next.
  `review_dish()` has the judge review the options in order and stops at the
  first PASS: that dish is the record's. A retry batch gets new seeds.
- **`recipe_card.py`** — the Card, `ctx.deps` of every tool: the record, the
  plan, every dish option (`Dish`: path, prompt, seed, batch) with its saved
  review, the voice, the captions. `gate_speech()` is plain code, tested
  offline by `test_gates.py`. The voice tool takes no text: it speaks the
  record's own `voice_line`, verbatim.
- **`judge.py`** — the dish-fidelity judge: brief built from the record row
  (positive sentences only), `Review` typed `PASS`/`RETRY` with a validator
  that requires problems and a fix on every RETRY.
- **`planner.py`** — turns the record into `dish_prompt` + `motion_prompt` +
  `caption_en`, the voice line's English subtitle. The voice line is the
  record's own `voice_line`, verbatim. The motion prompt is written for a
  2d-flat character (see the refinement note in the module docstring).
- **`captions.py`** — the subtitles and their timing: the line in Italian and
  in English (the default, for the shared assets), one cue as long as the
  WAV. They travel in the trace as the `captions` sidecar.
- **`gpu_tools.py`** — the Endpoint and Job plumbing: `ns.Endpoint` (Sana
  image, H100 spot, `HF_TOKEN` in env), the voice Job with the injected TTS
  script + request.json, cost tracking, cleanup helpers.
- **`trace.py`** — one trace per run (record, plan, every dish option with its
  seed and verdict, the voice, the captions, token usage, GPU costs) to
  `pipeline/runs/<run_id>/trace.json` and
  `s3://BUCKET/cuoco/runs/<run_id>/`.

## Provenance

`gpu_utils.py`, `agent_utils.py`, `media.py` and `job_gen.py` are adapted
from the course repo [DataTalksClub production-ai-agents-for-media-generation]
(02-multi-agent-media-workflows/code, MIT): the course's Endpoint/Job/cost
machinery, extended with the Italian voice kind and the factory's pins.
