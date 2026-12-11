# cuoco-factory — Il Cuoco, an Italian recipe media factory

Records in, media out: for each of 100 typical Italian recipes, the factory
produces a **dish illustration**, a **keyframe of the same chef presenting the
dish**, a **short spoken line in Italian**, and — for a 10-recipe sample — a
**5-second clip of the chef dancing beside the dish**. All GPU generation runs
on [Nebius Serverless AI](https://docs.nebius.com/).

This is the capstone project for
[DataTalksClub — Production AI Agents for Generative Media](https://github.com/DataTalksClub/production-ai-agents-for-media-generation)
(cohort 2026). The thesis under test: **a deliberately cast anchor character**
(reference sheet produced once, in a casting run) keeps identity consistent
across a batch better than per-record generation — and we measure whether a
frontier-model anchor beats an open-model anchor downstream.

## Pipeline

```mermaid
flowchart LR
    REC[recipe record] --> PL[Planner LLM: prompt JSON + voice line]
    PL --> DISH[Sana: dish illustration, fixed style]
    DISH --> J1{Judge: dish fidelity}
    J1 -- retry --> DISH
    J1 -- pass --> KEY[Qwen-Image-Edit: chef + dish, two references]
    KEY --> J2{Judge: identity + no text}
    J2 -- retry --> KEY
    J2 -- pass --> S3[S3: assets + trace]
    KEY -- top 10 --> VID[Wan2.2 I2V: dance clip, async Job]
    VID --> S3
    VOICE[Kokoro im_nicola: short Italian line] --> S3
```

Consistency strategy (Module 1 lessons): identity comes from the **anchor
sheet** (casting winner) carried through reference-based image editing;
cross-asset consistency comes from **image first, then image-to-video** on that
exact image; voice consistency comes from **one fixed preset voice**.

## Repository layout

| Path | What |
|---|---|
| `pipeline/` | The factory's code: agent, planner, judge, GPU tools, trace — plus `jobs/`, the scripts injected into Nebius Jobs |
| `scripts/` | Everything run by hand: the per-recipe run, casting, tuning — see [`scripts/README.md`](scripts/README.md) |
| `tests/` | pytest: unit tests and integration tests, offline |
| `data/` | `recipes_100.csv`, the input records |
| `assets/` | Pinned inputs the pipeline reads: the voice reference |
| `casting/` | Stage 0: the chef casting — open (Sana on Nebius) and frontier (OpenAI images API) variants over the same candidate prompts — and the selected anchor |
| `docs/` | [`proposal.md`](docs/proposal.md), [`project-rubric.md`](docs/project-rubric.md), decision records; `docs/internal/` holds working notes |
| `runs/` | What every run writes, locally: traces are committed, media goes to the bucket |

## Casting (stage 0)

Ten candidate chefs, same prompts for both legs of the A/B:

```bash
cp .env.example .env            # fill in tokens
python casting/casting_open.py      # Sana via Nebius Endpoint
python casting/casting_frontier.py  # gpt-image-1 via OpenAI API
```

Each run writes PNGs plus a `manifest.json` (prompt, seed/model pin, latency,
sha256, cost) under `casting/runs/<run_id>/`. Selection protocol and criteria:
[`casting/README.md`](casting/README.md).

## Status

- [x] Proposal drafted (`docs/proposal.md`)
- [ ] Casting run — open leg (Sana / Nebius)
- [ ] Casting run — frontier leg (gpt-image-1)
- [ ] Anchor sheet selected and frozen
- [ ] `recipes_100.csv` authored
- [ ] Pipeline (Module 2), batch at scale (Module 3), evaluation + observability + SLO (Module 4)

## License

MIT — see [LICENSE](LICENSE). The repository is private during development and
goes public before the capstone submission (15 Jan 2027), per the course
[reproducibility rubric](docs/project-rubric.md).
