# Capstone Plan — Il Cuoco, an Italian Recipe Media Factory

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
| `keyframe` | — (cast poses, recipe-independent) | The grandmother's two sprite poses (pointing, arms-open) are cast ONCE from the anchor, outside the batch: `scripts/sprite_cutouts.py` rebuilds them deterministically; the pointing pose is a pose transfer from the anchor with an external image model (ChatGPT, source kept out of the repo); the Nebius-native alternative under evaluation is Qwen-Image-Edit (two references) | none (offline elaboration) | Apache-2.0 (Hugging Face, anchor) |
| `voice` | `resemble-ai/chatterbox-multilingual` (PyPI `chatterbox-tts`, pinned at first run) | Text-to-speech with voice cloning (`WAV`, Italian; the line is spoken by the young voice-over, cloned from the synthetic reference `assets/voice/nonna-ref.wav`) | `gpu-l40s-a` (`1gpu-8vcpu-32gb`) | MIT (Hugging Face) |
| `clip` | `Wan-AI/Wan2.2-I2V-A14B-Diffusers` (pin revision at first run) | Image-to-video: the accepted dish is the **first frame**, the motion prompt asks the camera to pull back; ~5 s MP4 | Managed `wan22-i2v-a14b` endpoint on `gpu-h100` (spot) | Apache-2.0 (Hugging Face) |

The first-last-frame alternative (`Wan2.1-FLF2V-14B-720P` served from our
own container — a path the course teachers sanctioned at the 2026-12-16
Q&A) stays archived: with the grandmother composited as a sprite layer
(below), the landing frame no longer needs to be pinned, and the managed
I2V endpoint is the proven, zero-extra-engineering road (pilot passed on
record 095, 2026-12-22). `Kokoro-82M` stays in the code as the fallback
voice model.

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
    J1 -- pass --> S3[S3: assets + per-record trace]
    DISH --> VOICE[Chatterbox: Italian voice line, the young voice-over]
    VOICE --> S3
    DISH -- first frame --> VID[Wan2.2 I2V: zoom-out clip, async GPU Job]
    VID --> MARGIN[SDXL inpainting Job: the pan's left margin strip, per frame]
    MARGIN --> COMP[Compose rig: deterministic pan + sprite layer + caption + title + voice mux]
    S3 -- accepted voice.wav --> COMP
    COMP --> FINAL[final record clip, offline]
    FINAL --> S3
```

- **Brief → Planner (LLM) → GPU Tools → Judge/Checks → Object Storage:**
  the Planner turns the recipe record into structured JSON (`motion_prompt`,
  `caption_en`, speech text; the dish prompt is the record's canon column).
  The dish image is generated first and judged; the grandmother enters as a
  **sprite layer** (see below), never inside the generated video. Every
  accepted asset, its pins (model revision, seed, prompt id) and its judge
  verdicts land in object storage as part of a per-record trace.
- **Which step runs asynchronously:** the video pieces. The I2V clip and the
  margin-canvas outpainting are ticketed/long-running, so they run as GPU
  **Jobs** on the 10-record sample, with job IDs, persisted state and
  resume (Module 3); the final composition is an offline script
  (`scripts/video_compose.py`).
- **Two observable acceptance criteria the judge/check will enforce:**
  1. **Dish fidelity** — a VLM judge checks the dish against the record's
     component canon on two levels: every defining component present and
     right (otherwise RETRY), garnish components only noted on a PASS; and the
     image contains no readable text, signatures or watermarks. A failure
     retries at new seeds, up to 2 times, with the same prompt; target ≥ 95%
     accepted.
  2. **Identity + cleanliness** — identity is held by the cast sprite: the
     grandmother's poses were judged once against the anchor sheet at
     casting time (same character: face, hair, signature red floral apron),
     and per record the sprite is composited at the pixel level, so identity
     cannot drift with generation. The clip frame itself must contain no
     readable text besides the burned-in caption and title. Judge verdicts
     are validated against a human-labeled golden set (target: judge–human
     agreement ≥ 80% on a 30-record golden sample).

### The golden set: 30 cases outside the run, and 21 extra stills (2026-12-27)

The judge's agreement with human labels is measured on a golden set that
is **not** the run. The golden set measures the judge; the run of 100
measures the system. A case in both would be the test's own reference, so
every golden image comes from outside the run: images already rendered in
the 21–22 December batches, or stills rendered at seeds 1001 and up while
the run draws from seed 7 in batches of 8. The recipes are the same 100 —
a golden case and a run record sharing a recipe are two different images.

Why the size is 30: with 15 cases one image is worth 6.7 points, and an
80% agreement hides anything between roughly 48% and 99%; at 30 the lower
bound is about 63%. The labels are the director's, written blind — before
any judge verdict — with three separate checks (brief, content, style).

Why 21 stills were generated (`scripts/golden_stills.py`). The existing
pool held 48 usable images, but 32 of them were one recipe (095 lagane e
ceci, the clip pilot) and the rest two more (041, 053); on top of that
only 4–5 of the 23 judged ones are true PASSes. A golden set drawn from
that pool would have measured the judge on one dish, and on failures only:
the exercise of course lesson 4.1 showed that a golden set where every
case shares the same defect yields a high agreement that measures the
generator, not the judge. So seven recipes from seven different courses
(001, 004, 009, 027, 047, 064, 077) were rendered at the production pin
(1024×1024, 20 steps, guidance 4.5, same style prefix and scene suffix),
three seeds each. They are never judged in the run, voiced or composited.
One declared difference from the run: they carry only the global negative
prompt, because the recipe-specific negatives are written by the planner
at run time and do not exist yet.

### The judge: chosen on the golden-set agreement (2026-12-28)

Two candidate judges reviewed the same blind-labelled samples — the 30-case
tuning set, then a fresh 27-case hold-out labelled blind under the final
rubric (`scripts/golden_set.py`, results in `runs/golden-holdout-27/`).
On the hold-out, GLM-5.3-Flash agreed with the director's labels on 48.1%
(14 false retries, mostly real defining-component defects the director
accepted) and `nvidia/Nemotron-3.5-Super-VL` on 74.1% (2 false passes, 5
false retries), at one fifth of the latency and no 529 windows. The
director accepted Nemotron, the agreement declared as **about 75%** —
"3 in 4" — below the 80% target of the rubric criterion, honestly stated.
The known risk is the false passes: subtle visual defects (a chocolate-brown
ragù core, unreadable skewers) can slip through; the acceptance rate of the
run and the garnish notes are the counterweight. GLM-5.3-Flash stays the
planner. Licence: Nemotron is OpenMDW-1.1 (model card).

### The clip: composition method (proven on record 095, 2026-12-23/24)

The 5-second clip is assembled from generated pieces and deterministic
compositing — each piece is the one the director approved frame by frame.
All of it is implemented in `scripts/video_compose.py` (offline, per-record
via CLI); the control reproduces the approved `final-095-v9.mp4`
**byte-for-byte**.

```mermaid
flowchart LR
    DISH -- first frame --> ZOOM["clip 1: I2V zoom-out (generated, GPU Job)"]
    ZOOM --> SPLICE[splice at frame 32]
    CANVAS[margin canvas 1024x512, 49 frames] -- window slide --> PAN["clip 2: deterministic pan 3 s (offline)"]
    PAN --> SPLICE
    SPLICE --> SPRITE[grandmother sprite layer: enters pointing, hard swap to arms-open]
    SPRITE --> FREEZE[freeze-and-speak: last frame held ~2.5 s]
    FREEZE --> BURN[caption EN burn-in + recipe title]
    BURN --> MUX[voice mux, adelay at the swap] --> OUT[final clip]
```

- **Two distinct clips and their splice.** Movement 1 (0–2 s) is the
  **generated zoom-out**: the accepted dish feeds the managed Wan2.2 I2V
  endpoint with a pull-back prompt. Movement 2 (2–5 s) is the
  **deterministic pan**: a constant-size window sliding over the extended
  scene. A model-generated pan was tried and rejected frame by frame by the
  director (the plate deformed, re-centered, "walked on the table", and a
  giant hand was hallucinated) — the pan is a camera move, so it belongs to
  the deterministic tier; the zoom stays generated (rubric: video
  generation on GPU). The junction between the two movements is bridged by
  a **6-frame dissolve anchored to the zoom's last frame** (the director's
  verdict, 2026-12-24, on measured options: the bare step measured ≈ 60
  against an intrinsic motion of ≈ 5/frame; the dissolve brings the peak to
  ≈ 15, and beats the alternative of a seamless advancing lane, whose
  landing keeps the strip's dark vignette behind the character). The
  dissolve lives in the rig (`soften_junction`); the alternatives and their
  measurements are in the handoff (2026-12-24).
- **The left strip, via outpainting.** The pan reveals scene to the left
  that the dish frame never contained. A margin canvas (1024×512, the
  native aspect of the SDXL inpainting model, margin 134 px) is generated
  once per record as a GPU Job:
  `stabilityai/stable-diffusion-xl-1.0-inpainting-0.1` fills the masked
  left strip **per frame** (same seed per frame for temporal coherence —
  the pan moves ~2 px/frame), and a **strip-only manual composite** puts
  the generated pixels back onto the untouched scene: the model never
  re-synthesizes the dish. Canvases are stored as **PNG, never mp4** (the
  mp4 round-trip came back BGR-shifted and lossy). Trade-off, accepted by
  the director: the strip is generated content ("spectacular — it wins
  hands down") but temporally incoherent across frames, so it reads as an
  intentional authored vignette.
- **The grandmother is a sprite layer.** She is NEVER inside the generated
  video. Her two poses (entering, pointing at the dish; arms-open, the
  anchor pose) are recipe-independent cast assets
  ([`casting/sprites/`](../casting/sprites/README.md), rebuilt
  deterministically by `scripts/sprite_cutouts.py`); she slides in at the
  pan's speed with no fade (cut-out cardboard, in the spirit of the Luzzati
  reference), and at the start of the spoken line there is a **hard swap**
  between poses, aligned on the hair top so the head does not jump —
  flat-animation grammar, intentional.
- **Voice, caption, title.** The accepted Italian `voice.wav` (the young
  off-screen voice-over) is muxed onto the silent clip with an `adelay`
  that lands it exactly at the swap moment (`-c:v copy`, no re-encode).
  From that same moment the **English caption** burns in at the bottom
  (white with a dark outline), synchronized to the Italian line. The
  **recipe title** (Snell Roundhand script with an arc flourish, the
  English translation in parentheses below) is present on every frame: it
  is a deliberate recognition aid, because Sana's food photorealism has a
  material ceiling — the title tells you what you are looking at even when
  the textures stay semi-waxy.
- **Freeze-and-speak.** When the pan lands, the final frame is held for the
  remaining voice duration: the grandmother speaks over a still scene, and
  the clip always ends in the composed tableau.
- **Reproducibility and control.** The whole composition is offline and
  deterministic; with the 095 inputs and `--pose2-height 280` the rig
  reproduces the director-approved `final-095-v9.mp4` byte-for-byte
  (verified 2026-12-24), so any regression in the rig is caught against a
  real approved artifact. The production default (290) rests the bust on
  the bottom edge.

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
