# cuoco-factory — Il Cuoco, an Italian recipe media factory

Records in, media out. The goal, for each of 100 typical Italian recipes: a
**dish illustration**, a **short spoken line in Italian** with an English
caption — and, for a 10-recipe sample, a **5-second clip**: the camera pulls
back from the dish close-up (generated I2V), then pans over the scene as the
cast nonna enters as a sprite layer, the line plays and the English caption
burns in under the recipe-book title. The composition method is documented
in [plan § The clip](docs/plan.md). All GPU generation runs on
[Nebius Serverless AI](https://docs.nebius.com/).

This is the capstone project for
[DataTalksClub — Production AI Agents for Generative Media](https://github.com/DataTalksClub/production-ai-agents-for-media-generation)
(cohort 2026). The thesis under test: **a deliberately cast anchor character**
(reference sheet produced once, in a casting run) keeps identity consistent
across a batch better than per-record generation — and we measure whether a
frontier-model anchor beats an open-model anchor downstream.

**Track: Standard** (attempt 0, submit by 11 Jan 2027, 23:00 UTC — deadlines
moved to Mondays upstream). Reviewers: the run instructions are in
[Quickstart](#quickstart), the evidence in `runs/` (per-record traces
committed with their assets) and in `docs/`, and the criteria we score
against in [`docs/project-rubric.md`](docs/project-rubric.md).

## Contents

1. [What the factory does today](#what-the-factory-does-today) — the problem
   and the system
2. [The pipeline, one record through it](#the-pipeline-one-record-through-it)
3. [Main steps of the making of](#main-steps-of-the-making-of) — the six
   choices, with the images
4. [Anatomy of the clip](#anatomy-of-the-clip) — the clip is composed, not
   generated end-to-end
5. [Repository layout](#repository-layout)
6. [Quickstart](#quickstart)
7. [Tests](#tests)
8. [Status](#status)
9. [The capstone on the rubric's criteria](#the-capstone-on-the-rubrics-criteria)
10. [License](#license)

## What the factory does today

**The problem.** A regional Italian recipe book needs more than text: each of
its 100 recipes wants a dish illustration true to the recipe's own canon, a
spoken line that sounds like the cook, and (for ten of them) an animated clip.
Producing that by hand is weeks of work; producing it by generation alone is
unacceptable, because a generative model will happily serve a "torta della
nonna" without pine nuts, a plate with letters written in an alien alphabet,
or a plastic-looking sauce. The real problem of this capstone is therefore not
*generating* media — it is **closing the loop**: a machine judge that rejects
the wrong dishes and accepts the right ones, measured against a human eye,
and a factory cheap enough to pay for the rejections.

**The system.** One recipe record goes in (one row of
[`data/recipes_100.csv`](data/recipes_100.csv) — dish, region, course,
ingredients, the spoken line) and comes out with its dish illustration, its
spoken line and the captions, once a pinned vision judge has accepted the dish
against a two-level brief. Every model call is traced, every cost is booked,
every run resumes where it died. This README is the reviewer's map; the
[plan](docs/plan.md) has the whole factory, decision by decision.

<p align="center">
  <a href="https://lucapug.github.io/cuoco-factory/" title="Open the flipbook: 91 recipe cards, 10 playable clips">
    <img src="runs/cover/cover.png" width="380" alt="The recipe-book cover — click to open the flipbook">
  </a><br>
  <sub>Click the cover to browse the flipbook — 91 recipe cards, 10 playable clips</sub>
</p>

## The pipeline, one record through it

```mermaid
flowchart TD
    REC["Recipe record: one row of data/recipes_100.csv"] --> CANON["Component canon: the dish as its parts, reviewed once by the director"]
    CANON --> PROMPT["Dish prompt: the canon under the series style, assembled by code"]
    REC --> PLANNER["Planner sub-agent: recipe negatives, motion prompt, English caption"]
    PROMPT --> BATCH["Dish batch: Sana on a spot Endpoint, the same prompt at 8 seeds"]
    BATCH --> JUDGE{"Judge: dish fidelity, option by option"}
    JUDGE -->|"RETRY: the next option"| JUDGE
    JUDGE -->|"no PASS in the batch: one more batch, new seeds"| BATCH
    JUDGE -->|"first PASS"| VOICE["Voice Job: Chatterbox on a spot GPU, the record's line in Italian"]
    VOICE --> TRACE["trace.json: plan, options with seed and verdict, captions, tokens, GPU costs"]
```

One `generate_dish` call is a batch, not a single try: the same prompt at
eight explicit seeds, because the same prompt and seed still render
differently from one call to the next. The judge reviews the options in order
and stops at the first PASS: that dish is the record's. With no PASS in a
batch, the agent makes another batch at new seeds, at most three — the same
prompt: the canon is the contract. The judge checks the dish on two levels
against the same canon: a defining component missing or wrong is a RETRY, a
garnish component missing is a PASS with a note.

Three rules are code, not instructions, so the agent cannot skip them: no
voice before a dish PASS; the voice speaks the record's own `voice_line`,
verbatim; the Endpoint is stopped when the run ends, whatever happened to the
agent.

Every run leaves a trace — the plan, every option with its seed and verdict,
the voice and its captions, the token usage, the GPU costs and every GPU
substitution — in `runs/<run_id>/trace.json` and in the bucket. The first
complete record's trace is committed:
[`runs/20261211T155006Z/trace.json`](runs/20261211T155006Z/trace.json)
(eight options, PASS at seed 9, 0.39 USD of GPU time).

---

## Main steps of the making of

The six steps the capstone went through, each with the choice that shaped the
rest. The full record lives in
[`docs/internal/handoff-capstone.md`](docs/internal/handoff-capstone.md).

**1. Casting the chef (stage 0).** The series' face was chosen before any
recipe ran: ten prompts, two A/B legs — Sana on a Nebius Endpoint, and
`gpt-image-2.6-sunburst` via the OpenAI images API. The open leg's nonna is
the production anchor; the grandmother enters every clip as a composited
sprite, so her identity cannot drift with generation.

| Open leg (the winner) | Frontier leg |
|---|---|
| ![The nonna, open leg](casting/anchor/anchor-open.png) | ![The nonna, frontier leg](casting/anchor/anchor-frontier.png) |

Method and decision record: [`casting/README.md`](casting/README.md),
[`casting/anchor/SELECTION.md`](casting/anchor/SELECTION.md).

**2. The canon, 100/100.** Each dish is not a prompt: it is a reviewed
component canon (defining parts vs garnish), drafted by the planner in English
and corrected once by the director. The canon is the whole visual contract —
it assembles both the dish prompt and the judge's brief, so prompt and
judgment can never drift apart.

**3. The style pivot: storybook → photoreal.** Live runs showed Sana painting
the illustration frame onto the food itself (glossy-plastic dishes,
2026-12-21). The director's call: photorealistic food in a rustic kitchen, no
painted scene. The four-candidate comparison that closed it:

![The style pivot on 053: baseline, storybook, painterly, photoreal](casting/runs/20261220T125836Z-style/casting-sheet-style-pivot.jpg)

**4. The judge, measured against the director's eye.** The two-level brief
(defining components → RETRY; garnish gaps → a note) came first; then the
judge was *measured*, not trusted: two blind-labelled golden sets (30 tuning
+ 27 hold-out cases) showed the sitting judge agreeing with the director on
48% of the hold-out and the challenger on 74% — Nemotron took the job
(declared ~75%), and the rubric was rewritten around the disagreements (a
light dusting is not a "scattered" violation). The blind labelling form is in
the repo: [`runs/golden-set-30/index.html`](runs/golden-set-30/index.html).

**5. The run of 100 — and the interruptions.** 91/100 recipe cards complete
(dish + voice) at 0.043 USD per accepted asset, with a REAL mid-wave stop
recovered at zero regenerations, plus two live incidents fixed in flight (a
multi-wave stale-endpoint restart, and a mid-run credential expiry that once
double-billed the voice wave — the fix now leaves a failed Job open for
resume, never resubmits it). The two-pose grandmother rig, built for the
pilot (on the dark ground the poses share, as they share the same height and
baseline — the pan-residue ring that the first cutout dragged behind the head
was finally segmented away):

![The two poses, same height and baseline](casting/sprites/sprite-pair.png)

**6. Ten clips, approved.** The 095 recipe's composition rig (zoom-out pilot,
deterministic pan, sprite layer, voice mux) applied to a director-curated
sample: one Wan Job piloted 8 records with a single weights load — 1.05 USD
in all — and every clip carries the AI disclosure in its metadata. The
series' cover, with the visible AI line, closes the set (it is at the top of
this README).
---

## Anatomy of the clip

The 5-second clip is **composed, not generated end-to-end**: no model ever
receives "ingredients → finished dish in a kitchen" as one prompt. Each layer
has its own tool, and only two of them are generative.

| Layer | What makes it | Generative? |
|---|---|---|
| Dish frame | the recipe's judged dish still — the Sana option that passed the brief | yes (Sana, 8 seeds, judged) |
| Zoom-out, 0–2 s | Wan2.2-I2V-A14B on a spot H100 Job: the judged still is the first frame; the model only moves the camera | yes (I2V) |
| Wide-frame margin | SDXL-inpainting Job outpaints the side band the zoom reveals, on the native 1024×512 canvas | yes (inpainting) |
| Pan, 2–5 s | a fixed-speed slide over the outpainted canvas, computed in code | **no — deterministic** |
| The grandmother | a 2D sprite cut from the cast character sheet, two poses, composited over the scene | **no — cutout + overlay** |
| Voice + captions | Chatterbox clone (young off-screen voice-over), EN caption burn-in, IT SRT sidecar | yes (TTS) |
| Title + encode | recipe title overlay (Snell Roundhand + EN translation), single ffmpeg encode | no |

**Why layers instead of one prompt-to-video:** the dish has to be *judgeable*
before it moves, the character has to stay the same across 100 recipes, and
the camera must not improvise. That last one is not a preference — the
generated alternative was piloted and rejected frame by frame (the dish
deformed, drifted to the table centre, and sprouted a hand nobody drew);
the pilot is archived as knowledge, ~1.71 USD of tuition.

Everything except the zoom and the margin band is deterministic:
[`scripts/video_compose.py`](scripts/video_compose.py) rebuilds the final clip
to the byte (the suite asserts the byte-match), [`scripts/sprite_cutouts.py`](scripts/sprite_cutouts.py)
prepares the poses, [`jobs/outpaint_margin.py`](jobs/outpaint_margin.py)
outpaints the band, and [`scripts/clip_batch.py`](scripts/clip_batch.py)
drives the batch — one Wan Job and one SDXL Job served 8 records with a
single weights load, 1.05 USD for the 10 clips.

---

## Repository layout

| Path | What |
|---|---|
| `pipeline/` | The factory's code: agent, canon, planner, judge, batch driver, GPU tools, trace — plus `jobs/`, the scripts injected into Nebius Jobs |
| `scripts/` | Everything run by hand: the per-recipe run, casting, tuning — see [`scripts/README.md`](scripts/README.md) |
| `tests/` | pytest: unit tests and integration tests, offline |
| `data/` | `recipes_100.csv`, the input records, and `components_review.md`, the component canon as the director reviews it |
| `assets/` | Pinned inputs the pipeline reads: the voice reference |
| `casting/` | Stage 0: the chef casting — open (Sana on Nebius) and frontier (OpenAI images API) variants over the same candidate prompts — and the selected anchor |
| `docs/` | [`plan.md`](docs/plan.md), [`project-rubric.md`](docs/project-rubric.md), decision records; `docs/internal/` holds working notes |
| `runs/` | What each run writes. Git keeps the traces and the selected audio; the media (`runs/<run_id>/media/`) stays local and goes to the bucket |

To read the code: [`pipeline/README.md`](pipeline/README.md) says how the
pipeline is built and why, [`scripts/README.md`](scripts/README.md) what each
script does and costs, and a `trace.json` in `runs/` shows what one run
decided.

## Quickstart

```bash
uv sync                                   # the pipeline package, and pytest
cp .env.example .env                      # then fill it in: NEBIUS_API_KEY, BUCKET, optional HF_TOKEN
uv run pytest                             # the offline tests: they need no keys
uv run python scripts/run_041.py          # dry run: prints the flow, starts nothing
uv run python scripts/run_041.py --live   # the real thing: about 0.4 USD
```

The tests and the dry run work without keys. A live run also needs the
`nebius` CLI profile and the AWS CLI set up for the bucket, as in the course's
Module 1 — and it stops before spending anything if a variable is missing.

## Tests

```bash
uv run pytest    # unit and integration: offline, the same result on every run
```

| Tier | Where | What it checks |
|---|---|---|
| Unit | `tests/unit/` | Each rule in plain code: the component canon and the prompt it assembles, the two-level brief, the ride through a 529, the verdict store, the gates, the seeds and batches of the dish options, the captions, the live spot rate, the paths the pipeline reaches for |
| Integration | `tests/integration/` | The real agents end to end, on models that answer from a script and with the GPU faked: a PASS ends with the voice, the gate refuses the voice otherwise, a retry is the same prompt at new seeds, the trace is saved and uploaded with its assets. The batch driver on a real disk and state file: waves, limits, a dead judge, and a process killed mid-run (`os._exit`) whose resume renders nothing twice. Every script loads; the dry runs start nothing |
| Live | — | Nothing today: a check that needs the real services is a script in `scripts/`, run by hand |

Nothing the first two tiers can reach is able to start a GPU or call a paid
model, so they run in CI with no secrets: GitHub Actions runs them on every
push and pull request, on Python 3.12 and 3.14
(`.github/workflows/ci.yml`).

## Status

- [x] Casting (stage 0): both legs run, an anchor frozen for each —
  [`casting/anchor/SELECTION.md`](casting/anchor/SELECTION.md)
- [x] `data/recipes_100.csv`: 100 records, each with a reviewed component
  canon (planner draft → director review → `components` column applied,
  2026-12-22) — the dish prompt is the record's canon
- [x] Module 2 on one record: plan, dish options, judge, voice, captions,
  trace — one complete record (041)
- [x] Offline tests on every push, in CI (99)
- [x] Batch proven live on 3 records (041, 053, 095): interruption →
  resume held, 3/3 accepted first wave, 0.41 USD — the dish stage is ready
  for the whole set ([run evidence](runs/20261221T153616Z-batch/summary.json))
- [x] Group voice proven live end-to-end (one Job per group of lines,
  2026-12-22: [run evidence](runs/20261222T114930Z-batch/summary.json))
- [x] The clip, proven on record 095 (2026-12-23/24): I2V zoom-out pilot +
  digital pan over a generated margin canvas + the grandmother two-pose
  sprite rig + EN caption + recipe-book title + voice mux — the rig
  ([`scripts/video_compose.py`](scripts/video_compose.py)) reproduces the
  director-approved `final-095-v9.mp4` **byte-for-byte** (control), with
  the production default 290 resting the bust on the bottom edge; the
  sprites are recipe-independent
  ([`casting/sprites/`](casting/sprites/README.md))
- [x] The whole record set, in a batch (2026-12-28): **91/100 recipe cards
  complete — dish accepted, voice spoken — at 0.043 USD per accepted asset
  (3.91 USD in all)**, one real interruption recovered with zero
  regenerations; the SLO targets were written before the run and the check is
  in the run's [`slo.md`](runs/20261228T104751Z-batch/slo.md); **decision: go
  with conditions** — the p95 target was mis-specified (cumulative per record,
  not per image), and the director's live annotation stands: Sana is at its
  ceiling on composite dishes (plastic look, ingredient resemblance, the
  everywhere-signature defect of its storybook strength) — to be reviewed
  against the verified T2I alternatives
  ([readiness](runs/20261228T104751Z-batch/readiness.md),
  [brief](runs/20261228T104751Z-batch/capstone_brief.md)). The judge was
  chosen on data: two blind-labelled golden sets (30 + 27), Nemotron agrees
  with the director on ~75% of single images, GLM-5.3-Flash (the planner) on
  48%; every model call traced live (726 spans in the MLflow experiment
  `cuoco-factory`). Two live incidents, both now fixed: a multi-wave
  stale-endpoint restart (NOT_FOUND), and a mid-run credential expiry that
  once double-billed the voice wave — a failed wait now leaves the Job open
  for resume, never resubmits
- [x] The clip for the batch records (2026-12-28): **10 recipe clips** (095's
  approved `final-095-v19` + 9 new), produced in the voice-group pattern — ONE
  Wan Job piloted 8 records with a single weights load, ONE SDXL Job painted 8
  margin canvases — **1.05 USD in all** (platform-timestamped); each final
  carries the AI disclosure in its metadata, all ten live in object storage
  (`cuoco/runs/clip-batch/`); the recipe is per-record offline
  ([`scripts/clip_batch.py`](scripts/clip_batch.py), titles/captions approved
  per record, the director's aesthetic vetoes applied to the sample)
- [ ] Evaluation against the capstone criteria

The full running state lives in
[`docs/internal/handoff-capstone.md`](docs/internal/handoff-capstone.md).

## The capstone on the rubric's criteria

A synthetic answer to each of the 11 Standard criteria, with the evidence file
to open for depth. The run is
[`runs/20261228T104751Z-batch/`](runs/20261228T104751Z-batch/) (mirrored in the
bucket at `cuoco/runs/20261228T104751Z-batch/`); the one-page version for
reviewers is [`capstone_brief.md`](runs/20261228T104751Z-batch/capstone_brief.md).

| Criterion (0–2) | Our answer | Open this |
|---|---|---|
| Problem description | A production pipeline for a regional Italian recipe-book series: 100 records in, complete media cards out — dish, voice, clip — at a measured cost, with the judge calibrated against the director's own eye | [`docs/plan.md`](docs/plan.md), [README intro](#what-the-factory-does-today) |
| End-to-end system | **91/100 complete records** (dish accepted + voice spoken) through plan → render → judge → voice on Nebius Serverless AI; 9 exhausted records stay recorded, never silent | [`summary.json`](runs/20261228T104751Z-batch/summary.json), [`capstone_brief.md`](runs/20261228T104751Z-batch/capstone_brief.md) |
| Agent | A pydantic-ai agent whose tools plan (LLM), render (Sana Endpoint), judge (VLM) and speak (grouped Jobs); the batch driver persists a state file per run — job IDs, receipts, resumable waves | [`pipeline/README.md`](pipeline/README.md), one [`trace.json`](runs/20261228T104751Z-batch/001/trace.json) per record |
| Image generation | Sana 1600M at the pinned pin: **1104 images generated for the run and stored in object storage** | [`summary.json`](runs/20261228T104751Z-batch/summary.json) → `rendered_illustrations` |
| Audio generation | Chatterbox (voice cloned from the committed synthetic reference): **91 voice lines spoken in 8 grouped Jobs and stored** | [`summary.json`](runs/20261228T104751Z-batch/summary.json) → `voice_jobs` |
| Video generation | Wan2.2 I2V: **10 clips generated for the run and stored** (`cuoco/runs/clip-batch/`), composed offline by the byte-match-controlled rig | [`scripts/clip_batch.py`](scripts/clip_batch.py), [`docs/plan.md`](docs/plan.md) §The clip |
| Cost | **0.043 USD per accepted asset** (total 3.91: GPU 2.40 incl. voice 1.00, models 1.51), inside the 5-USD budget the run enforces itself | [`slo.md`](runs/20261228T104751Z-batch/slo.md), `summary.json` → `cost_per_accepted_asset_usd` |
| Reliability | A REAL mid-wave stop plus 3 resumes: `regenerated_count = 0`, fingerprints unchanged — nothing rendered before was paid for twice | [`readiness.md`](runs/20261228T104751Z-batch/readiness.md) row 1, `summary.json` → `regenerated_count` |
| Observability | Every model call traced live (726 spans in the MLflow experiment `cuoco-factory`) + one trace.json per record + the SLO dashboard table | [`slo.md`](runs/20261228T104751Z-batch/slo.md), readiness row 3 |
| Reproducibility | Public MIT repo: pinned model revision, seeds, steps/guidance, the CSV records and the run instructions (`Quickstart` above) including API and storage configuration | [Quickstart](#quickstart), [`docs/licences.md`](docs/licences.md) |
| Sharing | A published post on the golden-set story (LinkedIn); the detailed blog post is the remaining gap | `capstone-parte6/` in `cuoco-factory-refs/` |

The SLO targets were written **before** the run ([`slo.yaml`](slo.yaml), with
the `why` of each number); the check is in the run's
[`slo.md`](runs/20261228T104751Z-batch/slo.md) together with the director's
go-with-conditions decision and its three owned conditions.

## License

MIT — see [LICENSE](LICENSE). The repository is private during development and
goes public before the capstone submission (attempt 0: 11 Jan 2027, 23:00 UTC
— deadlines moved to Mondays upstream),
per the course [reproducibility rubric](docs/project-rubric.md).
