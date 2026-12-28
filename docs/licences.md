# Licences — what the pipeline uses, and what may it be used for

One line per model, checked on the stated date against the model card or the
catalogue page. Sana's "research purposes only" is fine for this course
capstone and **not** for commercial use of the images.

| Model | Role | Licence | Checked | Note |
|---|---|---|---|---|
| Efficient-Large-Model/Sana_1600M_1024px (revision ac0da2ff) | dish images | Sana model licence: **research purposes only** | 2026-12-28 | the series is course work; commercial use of the dishes is out of scope |
| nvidia/Nemotron-3.5-Super-VL | judge (2026-12-28 decision) | **OpenMDW-1.1** | 2026-12-28 | read on the Token Factory console card; public shared endpoint "for testing, not production" — availability may change without notice |
| zai-org/GLM-5.3-Flash | planner | on the Token Factory model card — **to verify before publishing** | 2026-12-28 | recorded as to-verify, not assumed |
| hexgrad/Kokoro-82M | fallback voice | **Apache-2.0** | 2026-12-28 | |
| chatterbox (Resemble AI) | production voice | per its repository — **to verify against the repo's LICENSE before publishing** | 2026-12-28 | the pipeline pins the model, not its text |
| Wan2.2-I2V | the clip pilot | per its model card — **to verify** | 2026-12-28 | one accepted pilot; the composition rig uses it as input |
| SDXL-inpainting (margin canvas) | the pan's margin strip | **CreativeML Open RAIL++-M** | 2026-12-28 | |

The reference-audio rule of the repo (repo hygiene): the voice reference is a
committed synthetic sample (`assets/voice/nonna-ref.wav`), not a cloned real
person; direct external-model products stay out of the repo
(`cuoco-factory-refs/`), our deterministic elaborations stay in it.
