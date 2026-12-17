# Stage 0 — The casting

Before the factory runs, we cast the chef. One casting brief, **two legs over
the exact same candidate prompts** ([`candidates.json`](candidates.json)):

| Leg | Script | Generator | Cost model |
|---|---|---|---|
| open | [`casting_open.py`](casting_open.py) | Sana `1600M` on a Nebius Serverless AI Endpoint | GPU-seconds: fixed F + marginal `c = rate × t_gen` |
| frontier | [`casting_frontier.py`](casting_frontier.py) | `gpt-image-2.6-sunburst` via the OpenAI images API (`--model` knob; `gpt-image-1` was retired from the API on 2026-12-01) | per-image API price (token-based; final figure from Billing) |

This A/B is the project thesis: **which anchor survives 100 downstream
reference-based generations better?** The winner of each leg is carried into
the pipeline as the reference sheet; the Module 4 judge + human golden set
measure how much identity degrades downstream for each.

## Methodology: design loop vs experiment

Two distinct activities, kept separate so the comparison stays clean:

1. **Design loop (iterative, open leg only).** Casting rounds explore the
   character space and converge the brief. Round 1 (10 archetypes, run in the
   course fork as Homework 1) found the direction; round 2 (c11–c16) applies
   the human director's feedback to the *prompts* — the models learn nothing
   between calls; the information lives in the brief. Each round costs ~$0.13
   on the Endpoint. The loop ends when a winner emerges and the brief is
   **frozen**.
2. **Experiment (one shot per leg, identical brief).** The frozen brief runs
   on both legs — same prompts, same settings, same selection criteria. Each
   leg yields one human-picked anchor. Symmetry rule: if the brief ever
   changes again (v3), *both* legs re-run on it.

### Round 1 → round 2 was prompt engineering driven by human evaluation

The casting director evaluated round 1 in natural language ("too realistic",
"cropped waist-up", "a Nordic grandmother", "not goofy enough"); the engineer
mapped each note to token-level changes in the brief. The models are frozen
and learn nothing between calls — only the tokens condition (Module 1's
"niente sta nella memoria del modello, tutto sta nelle frecce"). The same
loop, automated, is what the pipeline's Planner LLM will do per recipe.

| Director's feedback (round 1) | Prompt-engineering change (brief v2) |
|---|---|
| bandana-beard: too photorealistic, not funny | style prefix strengthened: `2d storybook illustration`, `flat illustrated look, not photographic` |
| handlebar-laugh cropped at the waist; older-mustache too small in frame | new `framing` clause in every prompt: `medium full shot, the character fills the frame, head to shoes visible` |
| nonna concept loved, but rendered Nordic | identity traits made explicit and countable: `dark silver-streaked hair in a low bun, warm olive skin, kind wrinkles, red floral apron` |
| freckles likable but "the handsome cook", not goofy | generic pose replaced by a characterful action: `singing into a wooden spoon like a microphone, huge goofy grin` |
| neckerchief-dance: face ambiguous (nose unreadable) | candidate dropped; new selection criterion: `faces must be unambiguous` |
| clips must show silly pirouettes and a theatrical dish-presenting bow | motion spec recorded in the brief note; candidate c11 renders the bow as a pose test |

The round-1 motion note above is historical: the motion spec was revised on
2026-12-13, after the anchor was chosen (the pirouette + theatrical bow does
not suit the nonna). The current spec lives in
[`anchor/SELECTION.md`](anchor/SELECTION.md).

What the A/B measures is **downstream identity survival**, not sheet
prettiness: both anchors drive the same per-recipe reference generations on a
sample, and the judge (validated on the human golden set) counts how much
identity survives. If one leg yields no usable candidate at all, that is
recorded as a result, not a failure of procedure.

### Round 2 → round 3: the frozen brief met a second generator, and the gap showed

The v2 experiment ran as designed (frozen brief, one shot per leg). The
frontier sheet came back **on-brief but off-brand**: heavier builds
("robust" taken literally), a semi-realistic nonna ("poco fumettistica e
per niente buffa"). Diagnosis: the brand — cartoon, comic — was never an
instruction. Sana's cartoonish softness was small-model *bias*; a stronger
generator reads "storybook gouache" painterly-literally and fills gaps with
its cultural priors (the "small" nonnetto came back stocky). Recorded as a
result, and per the symmetry rule the brief moved to **v3** with both legs
re-run (ids c21–c26):

| Director's feedback (frontier v2 sheet) | Prompt-engineering change (brief v3) |
|---|---|
| all male candidates render overweight | `robust` → `average sturdy build`; the nonnetto gains explicit `slim` |
| nonna realistic, not cartoonish, not funny | style prefix now says CARTOON: `2d cartoon illustration, friendly caricature proportions, expressive comic faces`; the nonna gains `soft rounded friendly face, exaggerated warm smile` |
| (discovery) Sana's cartoon look was never an instruction | the brand becomes explicit tokens — portable across generators, which is exactly what the per-recipe Planner needs |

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

Same candidate prompts, same manifest schema. The images API exposes no seed,
so the frontier leg is pinned by model + quality + prompt only — the manifest
records that (plus the API-reported usage tokens per call). The model is a
`--model` knob: image models retire (gpt-image-1 did), and
`GET /v1/models` filtered on "image" lists what a key can actually reach —
prefer a dated snapshot id when one exists. Manual requests in the ChatGPT
app are fine for play, but they are not reproducible: the project path is
the API.

## Selecting the anchor

Human casting: review both candidate sheets against the criteria stored in
[`candidates.json`](candidates.json) (identity legibility, full body visible,
expressiveness for the balletto, style fit with dish illustrations, clean
render). Then freeze the winner:

```bash
mkdir -p casting/anchor
cp casting/runs/<run_id>-open/<winner-slug>.png casting/anchor/anchor-open.png
cp casting/runs/<run_id>-frontier/<winner-slug>.png casting/anchor/anchor-frontier.png
```

Record the choice (and why) in `casting/anchor/SELECTION.md`. The anchor PNGs
and manifests are committed: they are the provenance every later asset
references.

## Housekeeping

- A running Endpoint bills while `RUNNING` — stop it right after the run.
- Never commit `.env`, tokens or API keys.
- Both legs share `candidates.json`; if you ever change a prompt, bump the
  candidate `id` so manifests stay comparable across versions.
