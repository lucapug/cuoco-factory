# pipeline — one recipe, end to end

The per-recipe factory. One run takes one row of `data/recipes_100.csv` and
produces a dish illustration and the recipe's spoken line, judged before it
counts. This is the capstone's Module 2 layer: an agent with GPU tools, a
separate judge in the loop, a per-run ledger (the Card), and a per-run trace
(costs, verdicts, pins) in the bucket.

## Run it

```bash
uv sync                                        # once: .venv + uv.lock
.venv/bin/python -m pipeline.test_gates        # offline: the gate tests, no LLM
.venv/bin/python -m pipeline.run_041           # dry: prompts and flow, no cost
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
| Dish render | 1024x1024, 20 steps, guidance 4.5, seed 7 |
| Voice model | `hexgrad/Kokoro-82M`, voice `im_nicola`, lang `i` (Italian) |
| Judge | `zai-org/GLM-5.3-Flash` on Nebius Token Factory, pinned, no fallback |
| Dish GPU | L40S, spot (endpoint) · Voice GPU | L40S, spot (Job, `santa-worker` image) |
| Bucket layout | `cuoco/runs/<run_id>/` — trace.json + assets |

Negations never go in the prompts (Sana ignores them): they live in
`negative_prompt` (`text, letters, watermark, logo, people, photographic`).

## Design (Module 2 patterns)

- **`agent.py`** — `media_agent`, one run per recipe: `plan_recipe` (agent
  delegation to the planner sub-agent, once per card) → `start_dish_endpoint`
  / `generate_dish` / `stop_dish_endpoint` (the agent owns its Endpoint) →
  `review_dish` (the judge as a tool, one review per image, saved on the
  Card) → `generate_voice` (a spot Job, gated in plain code: no dish PASS,
  no voice).
- **`recipe_card.py`** — the Card, `ctx.deps` of every tool: the record, the
  plan, the dishes with their saved reviews, the voice. `gate_speech()` is
  plain code, tested offline by `test_gates.py`.
- **`judge.py`** — the dish-fidelity judge: brief built from the record row
  (positive sentences only), `Review` typed `PASS`/`RETRY` with a validator
  that requires problems and a fix on every RETRY.
- **`planner.py`** — turns the record into `dish_prompt` + `motion_prompt`.
  The voice line is the record's own `voice_line`, verbatim. The motion
  prompt is written for a 2d-flat character (see the refinement note in the
  module docstring).
- **`gpu_tools.py`** — the Endpoint and Job plumbing: `ns.Endpoint` (Sana
  image, L40S spot, `HF_TOKEN` in env), the Job with injected
  `job_gen.py` + request.json into the `santa-worker` image, cost tracking,
  cleanup helpers.
- **`trace.py`** — one trace per run (record, plan, per-asset pins and
  verdicts, token usage, GPU costs) to `pipeline/runs/<run_id>/trace.json`
  and `s3://BUCKET/cuoco/runs/<run_id>/`.

## Provenance

`gpu_utils.py`, `agent_utils.py`, `media.py` and `job_gen.py` are adapted
from the course repo [DataTalksClub production-ai-agents-for-media-generation]
(02-multi-agent-media-workflows/code, MIT): the course's Endpoint/Job/cost
machinery, extended with the Italian voice kind and the factory's pins.
