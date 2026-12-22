# scripts — what you run by hand

Everything in here talks to real services and costs money, so none of it is a
test and none of it runs in CI. The offline tests are in `tests/`; the
pipeline's own code is in `pipeline/` and is never run directly.

Run from the repository root, after `uv sync` and a filled `.env` (see
`.env.example`).

| Script | What it does | What it costs |
|---|---|---|
| `run_041.py [--live]` | The factory on one recipe (041, torta della nonna): plan, dish options, judge, voice, trace. Without `--live` it prints the flow and stops. | Live: one Sana Endpoint session plus one voice Job — about 0.4 USD for a complete record |
| `check_voice_job.py` | The voice Job alone, outside the agent's gate: proves the platform side (worker image, in-Job install, model load). | One cold spot Job, about 0.2 USD |
| `voice_casting.py [--only a,b]` | The voice casting rounds: candidates for the director's ear, recorded in `docs/voice-selection.md`. | One cold spot Job per candidate |
| `tune_dish_041.py` | Compares dish prompt variants at a fixed seed, on one warm Endpoint. | One Endpoint session, about 0.2 USD |
| `style_casting.py [--live]` | Dish style casting (2026-12-20): storybook vs photoreal vs painterly on the same scene (041, 053, 095, two seeds), every image judged — the director picks the series style. Without `--live` it prints the prompts. | Live: one Endpoint session, about 0.3-0.6 USD |
| `tune_style_v3.py [--live]` | Tune round v3 (2026-12-20): component-grounded descriptions (one look detail per ingredient — the anti-collapse fix) x third-road styles (illustrated scene, photoreal dish materials) x 2 seeds, judged. Resumable like the casting. Without `--live` it prints the prompts. | Live: one Endpoint session, about 0.2-0.3 USD |
| `tune_style_v4.py [--live]` | Tune round v4 (2026-12-20): deep vs hybrid under the two-tier judge (defining components RETRY, garnish PASS with notes), steam dropped from the visual contract. Without `--live` it prints the prompts and the briefs. | Live: one Endpoint session, about 0.15-0.25 USD |
| `canon.py draft\|check\|apply` | The component canon. `draft`: the planner proposes the canon of every record that has none, into `data/components_review.md`; the director reviews that file once; `check` says what doesn't parse; `apply` writes the `components` column of the records file. `draft` is resumable | `draft`: one planner call per record, cents. `check` and `apply` are free |
| `batch_100.py [--records a,b] [--live]` | The batch: every record with a canon through the dish stage, in waves (plan, render on one Endpoint, judges in parallel), on one state file. Without `--live` it prints the prompts, the briefs and the limits. `--interrupt-after N` dies after N renders; `--resume DIR` continues the run from its state | One Endpoint session per render wave (about 0.17 USD) and cents of planner and judge calls |

Figures are from December 2026 runs on H100 spot; spot prices move, so a
live run reads the day's rate itself and writes it in its trace.

Two scripts are kept only as the record of runs that are over:
`tune_dish_041.py` (2026-12-09) and `style_casting.py` (2026-12-20) read a
dish prompt from the planner, and the planner no longer writes one. The tune
rounds v3 and v4 of 2026-12-20 ran with "photographic" in their negatives by
mistake; `settings.DISH_NEGATIVE_PROMPT` no longer has it, so a rerun would
render a different look from the one their manifests record.

The casting of the chef (stage 0) has its own scripts and write-up in
[`casting/`](../casting/README.md).
