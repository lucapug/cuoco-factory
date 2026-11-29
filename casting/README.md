# Stage 0 — The casting

Before the factory runs, we cast the chef. One casting brief, **two legs over
the exact same 10 candidate prompts** ([`candidates.json`](candidates.json)):

| Leg | Script | Generator | Cost model |
|---|---|---|---|
| open | [`casting_open.py`](casting_open.py) | Sana `1600M` on a Nebius Serverless AI Endpoint | GPU-seconds: fixed F + marginal `c = rate × t_gen` |
| frontier | [`casting_frontier.py`](casting_frontier.py) | `gpt-image-1` via the OpenAI images API | per-image API price |

This A/B is the project thesis: **which anchor survives 100 downstream
reference-based generations better?** The winner of each leg is carried into
the pipeline as the reference sheet; the Module 4 judge + human golden set
measure how much identity degrades downstream for each.

## Run the open leg (Nebius)

1. Create the Sana Endpoint in the Nebius console (Module 1, lesson 02 recipe;
   `gpu-l40s-a`, preemptible by default in cookbook templates).
2. `cp .env.example .env` and fill `SANA_BASE_URL` / `SANA_TOKEN`.
3. `python casting/casting_open.py --price-per-hour <what your run pays>`

The script polls readiness (only useful while the container is still cold),
generates the 10 candidates **in one run** (one startup, one model load),
writes PNGs and a `manifest.json`, and prints the cost summary with the
N=1000 projection (the Homework 1 numbers).

## Run the frontier leg (OpenAI)

1. `OPENAI_API_KEY=sk-...` in `.env`.
2. `python casting/casting_frontier.py --quality medium`

Same 10 prompts, same manifest schema. `gpt-image-1` takes no seed, so the
frontier leg is pinned by model + quality + prompt only — the manifest records
that. Manual requests in the ChatGPT app are fine for play, but they are not
reproducible: the project path is the API.

## Selecting the anchor

Human casting: review both candidate sheets against the criteria stored in
[`candidates.json`](candidates.json) (identity legibility, full body visible,
expressiveness for the balletto, style fit with dish illustrations, clean
render). Then freeze the winner:

```bash
mkdir -p casting/anchor
cp casting/runs/<run_id>/open/c06-*.png casting/anchor/anchor-open.png
cp casting/runs/<run_id>/frontier/c01-*.png casting/anchor/anchor-frontier.png
```

Record the choice (and why) in `casting/anchor/SELECTION.md`. The anchor PNGs
and manifests are committed: they are the provenance every later asset
references.

## Housekeeping

- A running Endpoint bills while `RUNNING` — stop it right after the run.
- Never commit `.env`, tokens or API keys.
- Both legs share `candidates.json`; if you ever change a prompt, bump the
  candidate `id` so manifests stay comparable across versions.
