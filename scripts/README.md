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

Figures are from December 2026 runs on H100 spot; spot prices move, so check
them before a run.

The casting of the chef (stage 0) has its own scripts and write-up in
[`casting/`](../casting/README.md).
