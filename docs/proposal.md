# Capstone Proposal — Il Cuoco, an Italian Recipe Media Factory

> Filled from the course [proposal template](https://github.com/DataTalksClub/production-ai-agents-for-media-generation/blob/main/projects/proposal-template.md), Module 1 (Nov 2026).
> Numbers marked **(course)** come from course/own Module 1 measurements and are re-measured on our runs as the capstone progresses. Peer-review rubric: [`project-rubric.md`](project-rubric.md).

## 1. Problem and User

- **Who is the user or audience?**
  Home cooks, food-blog and newsletter authors, and small Italian-food brands
  who publish a steady stream of recipe content and need every post to look
  like it belongs to the same series. Today each illustration is generated (or
  commissioned) separately, so recurring characters and style drift or disappear.

- **What personalized media asset set does each run produce, and why does it matter?**
  One record = one Italian recipe. Per record the run produces:
  1. a **dish illustration** (the recipe's finished dish, one fixed storybook style),
  2. a **chef keyframe** — *the same cast chef* presenting that dish,
  3. a **short spoken line in Italian** by the chef (fixed voice),
  and for a deterministic 10-recipe sample, a **5-second clip** of the chef
  dancing beside the dish. It matters because identity is the product: a
  recognizable chef + consistent art style is what turns 100 separate images
  into one brand. The thesis under test: a **deliberately cast anchor
  character** (reference sheet made once) keeps that identity across the batch
  — and we A/B an open-model anchor against a frontier-model anchor.

## 2. Input Records (`CSV` or `JSONL`)

- **Dataset source:** authored by us from public Italian culinary knowledge
  (regions, courses, key ingredients) — no real personal data. 100 recipes
  spanning regions and course types.
- **Schema:**

  | column | example |
  |---|---|
  | `id` | `001` |
  | `recipe` | `carbonara` |
  | `region` | `lazio` |
  | `course` | `pasta` |
  | `key_ingredients` | `guanciale, pecorino, egg, black pepper` |
  | `voice_line` | `Ah, la carbonara! Mai panna, mai!` |

  The Planner LLM expands each record into `dish_prompt` / `motion_prompt` /
  speech text — prompts live in the pipeline, not in the data.
- **Target batch size for the capstone:** 100 records for image + audio;
  deterministic sample (`seed=42`, 10 records) escalated to video.

## 3. GPU Media Models

| Role | Exact Model ID & Revision | Modality | Target GPU & Preset | Licence |
|---|---|---|---|---|
| `dish` | `Efficient-Large-Model/Sana_1600M_1024px_diffusers` (`ac0da2ff…`) | Text-to-image (`1024x1024` PNG) | `gpu-l40s-a` (`1gpu-8vcpu-32gb`) | Apache-2.0 (Hugging Face) |
| `keyframe` | `Qwen/Qwen-Image-Edit-2511` (pin revision at first run) | Image editing with two references (chef anchor + dish image) | `gpu-h100` (course lesson-01b/04 preset family) | Apache-2.0 (Hugging Face) |
| `voice` | `hexgrad/Kokoro-82M` (`f3ff3571…`) | Text-to-speech (`MP3`, Italian preset `im_nicola`, lang `i`) | `gpu-l40s-a` (`1gpu-8vcpu-32gb`) | Apache-2.0 (Hugging Face) |
| `clip` | `Wan-AI/Wan2.2-TI2V-5B-Diffusers` (`b8fff731…`) | Image-to-video (`832x480` MP4, ~5 s) from the chef keyframe | `gpu-l40s-a` (`1gpu-8vcpu-32gb`) | Apache-2.0 (Hugging Face) |

Alternative under evaluation: `Wan-AI/Wan2.2-I2V-A14B-Diffusers` on `gpu-h100`
(course pin) if `TI2V-5B` motion quality is insufficient for the dance clips.

Casting stage (Module 1, outside the batch): the anchor sheet is generated
once from 10 candidate prompts — open leg on Sana/Nebius, frontier leg via
`gpt-image-1` — and the winning reference enters the batch as the keyframe's
identity reference.

## 4. Pipeline & Quality Checks

```mermaid
flowchart LR
    REC[recipe record] --> PL[Planner LLM: dish and motion prompts, voice line]
    PL --> DISH[Sana: dish illustration]
    DISH --> J1{Judge: dish fidelity}
    J1 -- retry --> DISH
    J1 -- pass --> KEY[Qwen-Image-Edit: chef keyframe from anchor + dish]
    KEY --> J2{Judge: identity and no text}
    J2 -- retry --> KEY
    J2 -- pass --> S3[S3: assets + per-record trace]
    DISH --> VOICE[Kokoro: Italian voice line, fixed preset]
    VOICE --> S3
    KEY -- sample seed=42 --> VID[Wan2.2 I2V dance clip: async GPU Job]
    VID --> S3
```

- **Brief → Planner (LLM) → GPU Tools → Judge/Checks → Object Storage:**
  the Planner turns the recipe record into structured JSON (`dish_prompt`,
  `motion_prompt`, speech text). The dish image is generated first, judged,
  then fed **together with the anchor sheet** into Qwen-Image-Edit as the two
  references for the chef keyframe — the course's cross-asset pattern (image
  first, then reference). Every accepted asset, its pins (model revision,
  seed, prompt id) and its judge verdicts land in object storage as part of a
  per-record trace.
- **Which step runs asynchronously:** the video clips. Wan2.2 generation is
  ticketed/long-running (course-measured ~722 s model load + ~157 s per clip
  **(course)**), so it runs as GPU **Jobs** on the 10-record sample, with job
  IDs, persisted state and resume (Module 3).
- **Two observable acceptance criteria the judge/check will enforce:**
  1. **Dish fidelity** — a VLM judge confirms that the record's
     `key_ingredients` are visible and plausibly arranged in the dish
     illustration, and that the image contains no readable text or watermarks.
     Failures retry up to 2 times; target ≥ 95% accepted.
  2. **Identity + cleanliness** — a VLM judge compares the keyframe against
     the anchor sheet (same chef: face, whites, signature garment) and again
     requires no readable text. Judge verdicts are validated against a
     human-labeled golden set (target: judge–human agreement ≥ 80% on a
     30-record golden sample) and identity-preservation rate is reported per
     casting leg (open vs frontier anchor).

## 5. Initial Budget Estimate (Using the Lesson 1.5 Cost Model)

Rates: `gpu-l40s-a` **$1.5484/h** = $0.0004301/s **(course, measured
2026-11-02, eu-north1, [nebius.com/prices](https://nebius.com/prices))**;
`gpu-h100` effective **$4.53/h** = $0.0012583/s (our own lesson-04 Job run,
2026-11-26). Spot pricing cut measured L40S/H100 costs by 23–54% in our
lesson-05 runs; the table below uses the conservative regular rates.

- **Marginal cost per asset `c = rate × t_gen`:**
  - dish (Sana, 4.42 s **(course)**): $0.0019
  - keyframe (Qwen-Edit, ~8.5 s at 20 steps **(course lesson-01b)**, on H100): $0.0107
  - voice (Kokoro, 1.88 s **(course)**): $0.0008
  - clip (Wan2.2-TI2V-5B, 157.49 s **(course)**): $0.0677
- **Fixed startup + load overhead `F = rate × (t_start + t_ready)` per worker run:**
  dish/voice shards ~$0.10–0.12 per Job **(course)**; clip load 722 s →
  $0.31 per Job **(course)**; keyframe H100 startup measured on first run.
- **Estimated total GPU cost for the batch** (100 image + 100 audio + 10 video
  records, ~20% retry allowance on images):

  | stage | fixed | marginal |
  |---|---|---|
  | 120 dish renders (2 shards, L40S) | $0.23 | $0.23 |
  | 120 keyframes (H100) | ~$0.20 (est.) | $1.28 |
  | 100 voice lines (1 shard, L40S) | $0.10 | $0.08 |
  | 10 dance clips (2 shard Jobs, L40S) | $0.62 | $0.68 |
  | casting stage 0 (10 open + 10 frontier) | — | ~$0.50 (incl. frontier API) |
  | **total** | | **≈ $3.9 < $5.00 cap** |

With spot rates (lesson-05: −23% H100, −54% L40S) the batch estimate drops to
roughly **$2.5**.
