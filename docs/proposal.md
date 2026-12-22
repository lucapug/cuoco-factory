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
  1. a **dish photograph** (the recipe's finished dish, one fixed style:
     photorealistic food photography in a real rustic Italian kitchen —
     director's pivot of 2026-12-22, previously an illustrated scene),
  2. a **cast keyframe** — *the same cast nonna* beside the dish (the clip's
     last frame),
  3. a **short spoken line in Italian**, with captions, spoken by a **young
     off-screen voice-over** — a second character exclaiming the line; the
     nonna herself never speaks in first person (two records excepted),
  and for a deterministic 10-recipe sample, a **5-second clip** on a keyframe
  path: the camera pulls back from the dish close-up as the nonna enters the
  frame and bows gently. It matters because identity is the product: a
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
  | `components` | `D: a twirled mound of spaghetti; D: crisp guanciale cubes on top; G: a dusting of pecorino` |
  | `voice_line` | `Ah, la carbonara! Mai panna, mai!` |

  `components` is the record's **component canon**: the dish as its parts,
  each with the look it has on the plate, tagged defining (`D:`) or garnish
  (`G:`). The Planner LLM drafts it and the director reviews it once (factory
  rule 7: the culinary canon is the user's authority); from then on the dish
  prompt is assembled from it, and the judge's brief is the same list split by
  tag — so what is drawn and what is checked can never disagree. The planner
  still writes, per record, the recipe's likely confusions, the motion prompt
  and the English caption. Prompts live in the pipeline, not in the data.
- **Target batch size for the capstone:** 100 records for image + audio;
  deterministic sample (`seed=42`, 10 records) escalated to video.

## 3. GPU Media Models

| Role | Exact Model ID & Revision | Modality | Target GPU & Preset | Licence |
|---|---|---|---|---|
| `dish` | `Efficient-Large-Model/Sana_1600M_1024px_diffusers` (`ac0da2ff…`) | Text-to-image (`1024x1024` PNG) | `gpu-l40s-a` (`1gpu-8vcpu-32gb`) | Apache-2.0 (Hugging Face) |
| `keyframe` | `Qwen/Qwen-Image-Edit-2511` (pin revision at first run) | Image editing with two references (chef anchor + dish image) | `gpu-h100` (course lesson-01b/04 preset family) | Apache-2.0 (Hugging Face) |
| `voice` | `resemble-ai/chatterbox-multilingual` (PyPI `chatterbox-tts`, pinned at first run) | Text-to-speech with voice cloning (`WAV`, Italian; the line is spoken by the young voice-over, cloned from the synthetic reference `assets/voice/nonna-ref.wav`) | `gpu-l40s-a` (`1gpu-8vcpu-32gb`) | MIT (Hugging Face) |
| `clip` | `Wan-AI/Wan2.1-FLF2V-14B-720P` (pin revision at first run) | First-last-frame video: the dish image is the **first frame**, the cast keyframe (the nonna bowing) is the **last frame**; ~5 s MP4 | `gpu-h100`, served from our own container with weights preloaded from a bucket volume | Apache-2.0 (Hugging Face) |

Nebius has no multi-keyframe video template: the FLF2V model runs from our
own container — a path confirmed by the course teachers at the 2026-12-16
Q&A. `Kokoro-82M` stays in the code as the fallback voice model.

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
    J1 -- pass --> KEY[Qwen-Image-Edit: cast keyframe, nonna bowing, from anchor + dish]
    KEY --> J2{Judge: identity and no text}
    J2 -- retry --> KEY
    J2 -- pass --> S3[S3: assets + per-record trace]
    DISH --> VOICE[Chatterbox: Italian voice line, the young voice-over]
    VOICE --> S3
    DISH -- first frame --> VID[Wan2.1 FLF2V: 5 s clip, async GPU Job]
    KEY -- last frame --> VID
    VID --> S3
```

- **Brief → Planner (LLM) → GPU Tools → Judge/Checks → Object Storage:**
  the Planner turns the recipe record into structured JSON (`dish_prompt`,
  `motion_prompt`, speech text). The dish image is generated first, judged,
  then fed **together with the anchor sheet** into Qwen-Image-Edit as the two
  references for the cast keyframe — the course's cross-asset pattern (image
  first, then reference). Every accepted asset, its pins (model revision,
  seed, prompt id) and its judge verdicts land in object storage as part of a
  per-record trace.
- **Which step runs asynchronously:** the video clips. First-last-frame
  generation is ticketed/long-running (a 14B model at 720P served from our
  own container, weights preloaded from the bucket volume), so it runs as
  GPU **Jobs** on the 10-record sample, with job IDs, persisted state and
  resume (Module 3).
- **Two observable acceptance criteria the judge/check will enforce:**
  1. **Dish fidelity** — a VLM judge checks the dish against the record's
     component canon on two levels: every defining component present and
     right (otherwise RETRY), garnish components only noted on a PASS; and the
     image contains no readable text, signatures or watermarks. A failure
     retries at new seeds, up to 2 times, with the same prompt; target ≥ 95%
     accepted.
  2. **Identity + cleanliness** — a VLM judge compares the keyframe against
     the anchor sheet (same character: face, hair, signature red floral
     apron) and again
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
  - voice (Chatterbox multilingual): a cold Job measured ≈ $0.17 per line
    (load included); the batch plan bakes the model and its weights into the
    Job image, so only generation time remains
  - clip (Wan2.1-FLF2V-14B-720P, on H100): to be measured at the first run —
    no course reference for this model
- **Fixed startup + load overhead `F = rate × (t_start + t_ready)` per worker run:**
  dish/voice shards ~$0.10–0.12 per Job **(course)**; keyframe H100 startup
  measured on first run; the FLF2V weights are preloaded from a bucket
  volume to keep the model load off the GPU clock.
- **Estimated total GPU cost for the batch** (100 image + 100 audio + 10 video
  records, ~20% retry allowance on images):

  | stage | fixed | marginal |
  |---|---|---|
  | 120 dish renders (2 shards, L40S) | $0.23 | $0.23 |
  | 120 keyframes (H100) | ~$0.20 (est.) | $1.28 |
  | 100 voice lines (Chatterbox, weights baked into the image) | measured on the batch run | measured on the batch run |
  | 10 clips (FLF2V-14B, H100 Jobs) | measured at the first run | measured at the first run |
  | casting stage 0 (10 open + 10 frontier) | — | ~$0.50 (incl. frontier API) |
  | **total, image + keyframes + casting** | | **≈ $2.4** — voice and video legs re-measured on our own runs |

With spot rates (lesson-05: −23% H100, −54% L40S) the fixed part drops
further; the run's own traces are the authoritative cost report.
