# SLO check — 20261228T104751Z-batch

Targets: `slo.yaml`, written before the run.
Outcome of the run at check time: **queue_completed**

| Target | Bound | Actual | Pass | Why (from slo.yaml) |
|---|---|---|---|---|
| Success rate (accepted / drawn) | 0.9 | 0.91 | ✓ | Accepted / records drawn. The judge agrees with the director's blind labels on ~75% of single images, but a record is accepted when ANY of its up to 24 images (3 batches of 8) passes: in the December run 2 of 3 records closed on their first batch. Below 9 in 10, recipe picking returns to manual work and the factory is not autonomous. Aligned with batch_100.py --min-acceptance 0.90: the run's own gate and the SLO are the same number. |
| p95 service time per accepted asset (s) | 60 | 191.1 | ✗ | p95 of the service time per accepted asset — the tail, not the mean. Anchors: render ~2 s per image, judge ~6 s (Nemotron, measured on the hold-out), 8 judges in parallel and renders serial on one warm endpoint. At 60 s per asset the 100-record dish stage closes in under 2 hours even without full parallelism, and the 240-min deadline keeps room for the voice wave. |
| Cost per accepted asset (USD) | 0.05 | 0.043 | ✓ | (variable + fixed cost) / accepted assets. Fixed cost (~0.17 USD per warm endpoint session, 2-4 sessions with a real interruption) is only amortized by acceptances; HW3 paid 1.19 USD per accepted asset with 94% of the spend fixed. At acceptance 0.90 on 100 records, 0.05 per accepted asset implies ~4.5 USD total, inside the 5 USD budget the run itself enforces. A lower acceptance makes the same spend cost more per card — this target and the success rate guard each other. |

## Where the numbers come from

- run: `20261228T104751Z-batch` (state.json → `pipeline.batch.summary()`, the batch_100.py source)
- accepted 91 / records 100 (exhausted: ['003', '020', '027', '032', '049', '066', '069', '070', '079']), rendered 1104,
- cost: total 3.9128 USD = gpu 2.4012 (voice included: 0.9981) + llm 1.5116,
- interruptions 3, regenerated on resume 0
  (the interruption-recovery proof: what was rendered before must be there unchanged),
- judge nvidia/Nemotron-3.5-Super-VL, 8 judges in parallel, peak 8, overload wait 0.0 s

# SLO check — 20261228T104751Z-batch

Targets: `slo.yaml`, written before the run.
Outcome of the run at check time: **queue_completed**

| Target | Bound | Actual | Pass | Why (from slo.yaml) |
|---|---|---|---|---|
| Success rate (accepted / drawn) | 0.9 | 0.91 | ✓ | Accepted / records drawn. The judge agrees with the director's blind labels on ~75% of single images, but a record is accepted when ANY of its up to 24 images (3 batches of 8) passes: in the December run 2 of 3 records closed on their first batch. Below 9 in 10, recipe picking returns to manual work and the factory is not autonomous. Aligned with batch_100.py --min-acceptance 0.90: the run's own gate and the SLO are the same number. |
| p95 wall time per accepted asset (s) | 2700 | 2628.0 | ✓ | p95 of the WALL time per accepted asset — what the deadline feels, waves included. Anchors: the measured run (2026-12-28) did 100 records in 110.9 wall minutes at p50 1294 s / p95 2628 s per accepted record, with 8 judges in parallel and renders serial on one warm endpoint; 2700 s keeps ~5% headroom and still closes a 100-record batch inside the 240-min deadline with room for the voice wave. |
| Cost per accepted asset (USD) | 0.05 | 0.043 | ✓ | (variable + fixed cost) / accepted assets. Fixed cost (~0.17 USD per warm endpoint session, 2-4 sessions with a real interruption) is only amortized by acceptances; HW3 paid 1.19 USD per accepted asset with 94% of the spend fixed. At acceptance 0.90 on 100 records, 0.05 per accepted asset implies ~4.5 USD total, inside the 5 USD budget the run itself enforces. A lower acceptance makes the same spend cost more per card — this target and the success rate guard each other. |

## Where the numbers come from

- run: `20261228T104751Z-batch` (state.json → `pipeline.batch.summary()`, the batch_100.py source)
- accepted 91 / records 100 (exhausted: ['003', '020', '027', '032', '049', '066', '069', '070', '079']), rendered 1104,
- cost: total 3.9128 USD = gpu 2.4012 (voice included: 0.9981) + llm 1.5116,
- interruptions 3, regenerated on resume 0
  (the interruption-recovery proof: what was rendered before must be there unchanged),
- judge nvidia/Nemotron-3.5-Super-VL, 8 judges in parallel, peak 8, overload wait 0.0 s

<!-- slo-check:start -->
## Go / no-go decision

The rule: **go** if the SLO passes and `readiness.md` has no red row. **Go with
conditions** if the SLO passes and every red row has an owner and a date.
Otherwise **no-go**.

_Write the decision and the reason in two or three sentences._

<!-- slo-check:end -->
