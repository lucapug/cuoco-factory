# pipeline — the factory's code

One run takes one row of `data/recipes_100.csv` and produces a dish
illustration and the recipe's spoken line, judged before it counts, with its
captions. This is the capstone's Module 2 layer: an agent with GPU tools, a
separate judge in the loop, a per-run ledger (the Card), and a per-run trace
(costs, verdicts, pins) in the bucket.

The package is imported, never run: the entry points are in `scripts/`, the
commands in the repository's [README](../README.md).

## Layout

| Module | What it holds |
|---|---|
| `settings.py` | Every pin: models, sizes, seeds, prices, paths |
| `agent.py` | `media_agent` and its tools |
| `canon.py` | The component canon: the `components` column, the dish prompt assembled from it, the review file |
| `planner.py` | The planner sub-agent: the recipe negatives, the motion prompt, the English caption — and the canon draft |
| `judge.py` | The dish-fidelity judge on two levels, the ride through 529s, the verdict store |
| `recipe_card.py` | The Card (the run's ledger), the Dish, the gates |
| `captions.py` | The subtitles and their timing |
| `gpu_tools.py` | The Endpoint and Job tools, the costs, the GPU events |
| `gpu_utils.py` | The CLI and S3 helpers, the cleanup |
| `media.py` | The image and video clients |
| `agent_utils.py` | The models and the tool-call printer |
| `trace.py` | The per-record trace |
| `batch.py` | The batch driver: a state machine per record, in waves, that survives an interruption |
| `jobs/` | The scripts injected into a Nebius Job |

## Pins

| What | Value |
|---|---|
| Dish model | `Efficient-Large-Model/Sana_1600M_1024px_diffusers` @ `ac0da2ff55fbe434795be0dce883042e4d49e2fc` |
| Dish render | 1024x1024, 20 steps, guidance 4.5. One batch = 8 options: the same prompt at seeds 7–14 (`DISH_SEED` + the option's index); at most 3 batches per record |
| Dish style | The series language in `settings.py`: an illustrated scene with the dish rendered in photographic materials (the director's verdict of 2026-12-20, "deep") |
| Voice model | Chatterbox Multilingual, cloned from the committed synthetic reference `assets/voice/nonna-ref.wav` (exaggeration 0.8, tail-trimmed); Kokoro `im_nicola` as the fallback — see [docs/voice-selection.md](../docs/voice-selection.md) |
| Judge | `nvidia/Nemotron-3.5-Super-VL` on Nebius Token Factory, pinned, no fallback — chosen on the golden-set agreement (74%, declared ~75%); GLM-5.3-Flash stays the planner |
| Dish GPU | H100 spot (Endpoint) · Voice GPU: H100 spot (Job, `santa-worker` image). The plan targets L40S, which had no spot capacity on 2026-12-09: the substitution is in the trace's `gpu_events` |
| Bucket layout | `cuoco/runs/<run_id>/` — trace.json + assets |

Negations never go in the prompts (Sana ignores them): they live in
`negative_prompt`, in two layers — the series rules in `settings.py` (text and
signatures, logos, people, nothing edible outside the dish) and, per record,
the dish's likely confusions, written by the planner. There is no
"photographic" among them: the dish is rendered in photographic materials, and
that negative would fight the style.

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
  first PASS: that dish is the record's. A retry batch is the same prompt at
  new seeds: the canon is the contract, and the judge's fixes go in the trace.
- **`recipe_card.py`** — the Card, `ctx.deps` of every tool: the record, the
  plan, every dish option (`Dish`: path, prompt, seed, batch) with its saved
  review, the voice, the captions. `gate_speech()` is plain code, tested
  offline in `tests/unit/test_gates.py`. The voice tool takes no text: it
  speaks the record's own `voice_line`, verbatim.
- **`canon.py`** — the component canon: one tagged list per record (`D:`
  defining, `G:` garnish) that feeds both sides, the dish prompt (all the
  lines, in order, under the series style) and the judge's brief (split by
  tag). The planner drafts it; the director reviews it once in
  `data/components_review.md`; `scripts/canon.py` writes it into the records
  file. Describing a dish component by component is what keeps it composed
  (tune v4, 2026-12-20).
- **`judge.py`** — the dish-fidelity judge: brief built from the canon
  (positive sentences only), `Review` typed `PASS`/`RETRY` with a validator
  that requires problems and a fix on every RETRY. Two levels (director's
  decision of 2026-12-20): a missing defining component is a RETRY, a missing
  garnish is a PASS with a `garnish_notes` entry. The judge is the neck of the
  pipeline (seconds to render, tens of seconds to judge), so `ride_out_overloads`
  waits out the Token Factory's 529 windows and `VerdictStore` never buys the
  same verdict twice.
- **`planner.py`** — turns the record into `negative_prompt` + `motion_prompt`
  + `caption_en`, the voice line's English subtitle. The dish prompt is not the
  planner's: it is the record's canon, assembled by `canon.py`. The voice line
  is the record's own `voice_line`, verbatim. The motion prompt is written for
  a 2d-flat character (see the refinement note in the module docstring).
- **`captions.py`** — the subtitles and their timing: the line in Italian and
  in English (the default, for the shared assets), one cue as long as the
  WAV. They travel in the trace as the `captions` sidecar.
- **`gpu_tools.py`** — the Endpoint and Job plumbing: `ns.Endpoint` (Sana
  image, H100 spot, `HF_TOKEN` in env), the voice Job with the injected TTS
  script + request.json, cost tracking, cleanup helpers.
- **`trace.py`** — one trace per run (record, canon, plan, every dish option
  with its seed, fingerprint, render time and verdict with its judge time and
  garnish notes, the voice, the captions, token usage, GPU costs at the spot
  rate the run was priced with) to `runs/<run_id>/trace.json` and
  `s3://BUCKET/cuoco/runs/<run_id>/`.
- **`batch.py`** — the Capstone Step (Module 3's state machine at the scale of
  the record): every record walks `pending → planned → rendered → accepted` or
  `exhausted`, and the driver works in waves — plan everything, render
  everything on one warm Endpoint, stop it, judge with several records in
  parallel. The state is one JSON file, saved after every option; a killed
  process is resumed from it: a recorded option is never rendered again, a
  judged one never judged again, an orphan Endpoint is closed and its
  unattended time goes in the run's cost. `summary.json` carries the proof.

## Provenance

`gpu_utils.py`, `agent_utils.py`, `media.py` and `jobs/job_gen.py` are
adapted from the course repo [DataTalksClub
production-ai-agents-for-media-generation]
(02-multi-agent-media-workflows/code, MIT): the course's Endpoint/Job/cost
machinery, extended with the Italian voice kind and the factory's pins.
