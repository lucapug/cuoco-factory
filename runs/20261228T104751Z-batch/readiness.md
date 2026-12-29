# Readiness review: run 20261228T104751Z-batch (the 100-run)

Five rows, each green or red with evidence; the `slo.md` of this run carries the
SLO table and the go/no-go decision.

| # | Row | Question | Status | Evidence | Owner | Date (if red) |
|---|---|---|---|---|---|---|
| 1 | Interruption recovery | Does a stopped run resume without redoing finished work? | **green** | `summary.json` → `regenerated_count = 0` and `changed_fingerprints = 0` after a REAL stop (the driver was told to die after 9 renders, mid-wave, with an endpoint orphaned and one rendered-but-unregistered option adopted from disk by sha256); `interruptions = 3` | — | — |
| 2 | Safety | What stops an unsafe or off-brand asset from shipping? | **green** | the two-level judge (Nemotron, pinned, no fallback) reviews every option against the record's brief: defining gaps → retry at new seeds (max 3 batches); a blocked asset never ships — the record is exhausted instead (9 records exhausted, listed in `summary.json`) | — | — |
| 3 | Permissions | Can a tool or a bug overspend or leak? | **green, with a note** | budget 5.0 USD / deadline 240 min / acceptance floor 0.90 written into the run's state before the launch and enforced by the controller (the run stopped at 3.91 USD); spot GPU only; `secrets_scan.json` CLEAN over the run and the repo (the `.env` store is out of scope by design). Note: the planner's model-fallback chain (GLM → MiniMax → Nemotron) can answer at another model's price — traced per call, priced conservatively | — | — |
| 4 | Model licences | May we use every model for this purpose? | **yellow → green by date** | `docs/licences.md`, one line per model: Sana **research purposes only** (fine for the course, blocks commercial use), judge Nemotron OpenMDW-1.1 (verified), Kokoro Apache-2.0, SDXL Open RAIL++-M; **to verify before any publishing: GLM (planner), Chatterbox, Wan2.2** | ZCode | 2027-01-11 |
| 5 | AI-content marking | Are outputs marked or disclosed as AI-generated? | **green** | BOTH routes implemented: (a) metadata — every one of the 10 clips carries the disclosure in its mp4 comment+description (verified per file); (b) visible label — the recipe-book cover (`runs/cover/cover.png`, mirrored to the bucket and to refs) shows "Every dish, voice and motion in this book is AI-generated." in red over the rule line. Cover layout: the director's eye is the last approval | — | — |

**Judge trust.** Agreement with the director's blind labels: **74.1% ≈ 75%**
(declared "3 in 4") on the 27-case hold-out (`runs/golden-holdout-27/`), after
the 30-case tuning set that produced rubric v2 (`runs/golden-set-30/`). Known
and accepted: 2 false passes on subtle visual defects; the counterweight is the
measured acceptance rate and the director's own card review before delivery.

**Decision** (rule in `slo.md`): **go with conditions** — SLO 2 of 3 (p95 missed
for a target-definition reason, owner + date in `slo.md`), the two red/yellow
rows above have owners and dates. Written by the director, 2026-12-28.
