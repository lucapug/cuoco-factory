# Voice selection — the nonna's voice

Cast like the visual anchor: generate candidates, let the director's ear pick,
document the why. The voice line used for every round is 041's
"La nonna non sbaglia mai!" (the same recipe the pipeline skeleton runs on).

## Decision (2026-12-11)

**Chatterbox Multilingual, cloned from a synthetic reference, exaggeration 0.8,
tail-trimmed** — the take `voice-2-ex0.8-trim` of round 2.

- **Model**: `chatterbox-tts` 0.1.7 (`ChatterboxMultilingualTTS`), MIT licence.
- **Reference timbre**: `assets/voice/nonna-ref.wav` — a SYNTHETIC clip: Kokoro's
  warm female voice `af_bella` reading an English line. The character's timbre
  is designed from generated material; no real person's voice is cloned.
- **Settings**: `language_id="it"`, `exaggeration=0.8` (the theatrical energy
  the director kept on every round), tail-trimmed with the energy gate
  (the vocoder keeps generating past the text end; the trim cuts it).
- **Not elderly yet**: the tone is pleasant but young. If the age reads too
  low in context, the lever is prosody (slower tempo, a slower reference),
  not a different timbre.
  **Superseded 2026-12-13**: the young tone turned out to be the design, not
  a defect — the speaker was re-cast as a **young off-screen voice-over**, a
  second character exclaiming each record's line (the nonna herself does not
  speak in first person). The timbre stays; what changed is who is speaking.

## Rounds

1. **Kokoro `im_nicola`** (3 takes, baseline/speed/paused): rejected — male and
   robotic in Italian (espeak-ng phonemization); the three takes also sounded
   identical to the director. `im_nicola` is a male voice by design.
2. **Chatterbox default voice** (default + exaggeration 0.8): more natural but
   male and young; the theatrical take carries a generated breath tail
   (~1.6 s) plus noise floor.
3. **Chatterbox cloned from synthetic female references** (raw + trimmed
   twins): `if_sara` (the only Italian female voice in Kokoro — young),
   `af_heart`, `af_bella`. Winner: the af_bella reference at exaggeration 0.8.

## Dropped candidates

- **XTTS-v2**: Coqui's TTS package requires Python <3.11 (the worker runs
  3.12) and its CPML licence doesn't fit the MIT project.
- **ElevenLabs**: excellent Italian voices, but an external API; kept as the
  fallback if Chatterbox quality ever falls short for the batch.

## Production wiring

`pipeline/settings.py` pins: `VOICE_MODEL="chatterbox"`,
`VOICE_EXAGGERATION=0.8`, `VOICE_REFERENCE` (`assets/voice/nonna-ref.wav`,
a pinned input of the pipeline, shipped to every speech Job through the bucket). The tail trim
runs in-job right after generation.
