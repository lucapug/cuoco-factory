# Anchor selection — open leg

**Winner: c14 `nonna-italiana`** — casting round 2, run
[`casting/runs/20261130T155009Z-open`](../runs/20261130T155009Z-open/manifest.json),
Sana `Efficient-Large-Model/Sana_1600M_1024px_diffusers` @ `ac0da2ff`, seed 7,
1024×1024, 20 steps, guidance 4.5. Frozen as [`anchor-open.png`](anchor-open.png)
on 2026-11-30.

## Why (the casting director's verdict)

- The nonna is the strongest brand for Italian home cooking. Round 1 rendered
  her Nordic; round 2 fixed it with explicit, countable Mediterranean traits
  (dark silver-streaked hair in a low bun, warm olive skin, kind wrinkles, red
  floral apron) — prompt engineering driven by the director's feedback.
- She is full body, the face is warm and unambiguous, and she holds the
  storybook style cleanly.
- The director's residual doubt — pirouettes and a presentation bow might suit
  the young freckles-goofy better — is resolved as a deliberate creative
  choice: **the surprise contrast between a warm grandmother and goofy
  physical comedy is the brand.** The comedy belongs to the character you
  least expect it from.

## Runner-ups (recorded for a future cast expansion)

- c12 `handlebar-laugh-fullbody`: the complete male anchor (full body, very
  legible face); Sana ignored "no hat", so a toque is part of his look.
- c13 `nonnetto-close`: the tender-brand option.
- c15 `freckles-goofy`: the funniest render — natural second character (the
  apprentice) if the factory ever casts a duo.

## A/B protocol note

For the frontier leg, the director picks the **same archetype (c14, the
nonna)** from the gpt-image-1 sheet, so the downstream identity comparison
isolates the generator, not the character choice.

## Motion spec (per-recipe clips)

**Silly pirouette + a theatrical dish-presenting bow** — deliberately in
contrast with the anchor's age and warmth. Motion lives in the per-recipe
motion prompts (Wan2.2 I2V on the judged keyframes), never in the anchor
reference itself.
