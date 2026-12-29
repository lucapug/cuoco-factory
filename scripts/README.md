# scripts — what you run by hand

Everything in here talks to real services and costs money, so none of it is a
test and none of it runs in CI. The offline tests are in `tests/`; the
pipeline's own code is in `pipeline/` and is never run directly.

Run from the repository root, after `uv sync` and a filled `.env` (see
`.env.example`). Video composition runs offline (no service calls) but stays
here because it is run by hand, per record.

| Script | What it does | What it costs |
|---|---|---|
| `batch_100.py [--records a,b] [--live]` | The batch: every record with a canon through the dish stage, in waves (plan, render on one Endpoint, judges in parallel), on one state file. Without `--live` it prints the prompts, the briefs and the limits. `--interrupt-after N` dies after N renders; `--resume DIR` continues the run from its state | One Endpoint session per render wave (about 0.17 USD) and cents of planner and judge calls |
| `canon.py draft\|check\|apply` | The component canon. `draft`: the planner proposes the canon of every record that has none, into `data/components_review.md`; the director reviews that file once; `check` says what doesn't parse; `apply` writes the `components` column of the records file. `draft` is resumable | `draft`: one planner call per record, cents. `check` and `apply` are free |
| `voice_casting.py [--only a,b]` | The voice casting rounds: candidates for the director's ear, recorded in `docs/voice-selection.md`. | One cold spot Job per candidate |
| `check_voice_job.py` | The voice Job alone, outside the agent's gate: proves the platform side (worker image, in-Job install, model load). | One cold spot Job, about 0.2 USD |
| `video_pilot.py [--crop …]` | The I2V clip pilot: a ticketed H100 Job animates an accepted dish into the zoom-out clip (road B, proven 2026-12-22). `--crop/--focus-y/--run-id` kept from the stretch arms (archived) | One spot Job, ~0.4-0.5 USD (weights download + load dominate) |
| `outpaint_margin_pilot.py` | The margin-canvas probe/producer: SDXL inpainting at native 1024×512 generates the left strip of the pan per frame, strip-only manual composite, PNG output. Produces the `margins/` canvas `video_compose.py` eats | One spot Job, ~0.3-0.5 USD for 49 frames |
| `flipbook.py [--out dir]` | Builds the flipbook: the cover, a clickable ToC by course, 91 recipe cards (dish JPEG ~900 px, canon, spoken line) and a theatre page per clip — a static site, no CDN, no services. Publish = copy the folder to a static host (the gh-pages branch goes live with the public repo): `git subtree split --prefix runs/flipbook -b gh-pages` then push it | zero (local) |
| `video_compose.py` | The final composition, OFFLINE (audio is AAC — VS Code's preview does not decode it: open the mp4 in a real player): pilot clip + digital pan over the margin canvas + the nonna two-pose rig + freeze-and-speak + EN caption + recipe-book title + voice mux + the 6-frame junction dissolve. Per-record via CLI. Controls: reproduces `final-095-v19.mp4` byte-for-byte with the default args (production) and `final-095-v9.mp4` with `--pose2-height 280 --no-junction-dissolve` (historical) | zero (local) |
| `golden_stills.py [--records a,b] [--seeds …] [--live]` | Golden-set stills: records rendered at the production pin with seeds from 1001 up, which the run never draws (it starts at seed 7). Dish only — no judge, voice or clip; the labels are the director's. Why they exist: `docs/plan.md`, "The golden set" | One Endpoint session (about 0.17 USD) |
| `slo_check.py --run <run> [--check]` | The SLO gate: reads `slo.yaml` (written before the run) and the run's own `state.json` via `pipeline.batch.summary()`, writes the table + the go/no-go block into the run's `slo.md`; `--check` exits 1 on any failed or missing target. A missing number fails — what cannot be shown does not pass | zero (local) |
| `sprite_cutouts.py` | Rebuilds the two grandmother sprites in `casting/sprites/` from the anchor and the ChatGPT pose transfer (rembg u2net → keep-largest → color-distance pan removal). Deterministic; direct external-model products stay out of the repo, our elaborations land in it | zero (local) |

Figures are from December 2026 runs on H100 spot; spot prices move, so a
live run reads the day's rate itself and writes it in its trace.

## archive/

Superseded experiment scripts, kept in git history and here for
provenance — most read a `dish_prompt` from the planner that no longer
exists (the dish prompt is the record's canon now), so they cannot rerun
as they are: `run_041.py` (the M2 skeleton), `tune_dish_041.py`,
`style_casting.py`, `tune_style_v3.py`, `tune_style_v4.py` (the style
discovery path, 2026-12-20; v3/v4 also ran with "photographic" in their
negatives by mistake — `settings.DISH_NEGATIVE_PROMPT` no longer has it),
`keyframe_midfield.py` and `video_stitch_pilot.py` (the archived video
arms: mid-field keyframe, generated pan — both studied and rejected by
the director, findings in `docs/internal/handoff-capstone.md`).
`jobs/archive/wan_i2v_stitch.py` is the stitch Job payload of the same
archived arm.

The casting of the chef (stage 0) has its own scripts and write-up in
[`casting/`](../casting/README.md); the two production sprites live in
[`casting/sprites/`](../casting/sprites/README.md).
