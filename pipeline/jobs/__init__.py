"""Scripts that run inside a Nebius Job — files to ship, not modules to import.

The pipeline injects one of these into the worker container (as `/job/<name>`)
together with a small request.json, and the Job writes its result into the
bucket. They are plain scripts on purpose: they only use the standard library
plus what the worker image (or their own in-Job venv) provides, because
nothing from this repository exists where they run.

- `job_gen.py` — Sana images and Kokoro speech on the Module 1 worker image.
- `openweights_tts.py` — Chatterbox Multilingual, the cast voice (see
  docs/voice-selection.md).
"""
