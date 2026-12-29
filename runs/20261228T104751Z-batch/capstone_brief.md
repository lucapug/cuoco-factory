# Capstone brief — «Il Cuoco», run of 2026-12-28

One page. Every claim points at a file; the run is `runs/20261228T104751Z-batch/`
(mirrored in the bucket at `cuoco/runs/20261228T104751Z-batch/`).

## What the factory does

An agentic factory that produces Italian recipe cards: a planner (GLM-5.3-Flash)
turns each record's canon into a dish prompt, Sana 1600M renders 1024×1024
options on a warm spot H100 (8 seeds per batch, 3 batches max), a pinned vision
judge (Nemotron-3.5-Super-VL, chosen on data — see below) reviews every option
against a two-level brief (defining components must be present AND integrated;
garnish gaps are only noted), accepted dishes are spoken by a cloned voice in
grouped spot Jobs, and the card clips are composed offline from the approved
pieces (`scripts/video_compose.py`, byte-match controlled).

## The measured run (100 records, 2026-12-28)

| Fact | Number | Where |
|---|---|---|
| Accepted recipes | **91 / 100** (75 on their first batch; 9 exhausted) | `summary.json` |
| All 91 spoken | 8 grouped voice Jobs | `summary.json` → `voiced_records = 91` |
| Total cost | **3.91 USD** (GPU 2.40 incl. voice 1.00, models 1.51) | `summary.json` |
| Cost per accepted asset | **0.043 USD** ≤ 0.05 SLO | `slo.md` |
| Acceptance | **0.91** ≥ 0.90 SLO | `slo.md` |
| p95 time per accepted asset | original target (60 s, written for per-image service) missed at 191.1 s cumulative / 2628 s wall — **redeclared 2026-12-29** on the wall definition (≤ 2700 s, measured 2628 s; condition 1 of the go-with-conditions): the run now passes 3/3 | `slo.md` |
| per accepted asset, wall | p50 21.6 min, p95 43.8 min (waves included); 100 records in 110.9 wall minutes | `summary.json` |
| Interruption recovery | `regenerated_count = 0`, fingerprints unchanged, after a REAL mid-wave stop and 3 resumes | `summary.json`, readiness row 1 |
| Judge health | 625 calls, 0 overload waits, peak 8 in parallel | `slo.md` evidence |
| Observability | every model call traced live: 726 spans in the MLflow experiment `cuoco-factory` | MLflow UI |

## SLO and decision

Targets were written **before** the run (`slo.yaml`, with the why of each).
Check: `slo_check.py --run … --check` → 2 of 3 pass. **Decision: GO WITH
CONDITIONS** (director, 2026-12-28, in `slo.md`): p95 target to be redeclared on
the wall-clock definition by 2027-01-08; dish quality (Sana's plastic look, poor
ingredient resemblance and mixing, and the everywhere-signature defect of its
storybook strength) to be reviewed against the verified T2I alternatives by
2027-01-18.

## Judge trust

Two blind-labelled golden sets: 30 tuning cases (produced rubric v2) and a fresh
27-case hold-out. The chosen judge agrees with the director's labels on
**74.1% ≈ 75%** (`runs/golden-holdout-27/agreement-v2.json`), declared as "3 in
4"; 2 known false passes on subtle defects. The losing candidate (GLM-5.3-Flash)
agreed on 48.1%.

## Risks

1. **Generator ceiling**: Sana is at its limit on complex composite dishes
   (director's live annotation, `handoff-capstone.md` 28 dic); acceptance is
   earned with retries the budget already pays.
2. **Judge false passes** (74% agreement): subtle defects can ship; the
   director's card review remains the final gate.
3. **Licences**: 3 entries to verify before publishing (`docs/licences.md`).
4. **AI-content marking**: not implemented yet — red readiness row, owner and
   date 2027-01-11 (`readiness.md`).
5. **Platform**: judge model on a public shared endpoint ("for testing") —
   availability may change; the recipe-book cards do not depend on it once run.
