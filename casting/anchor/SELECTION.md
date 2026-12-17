# Anchor selection — both legs of the casting A/B

## Leg A (open) — winner and PRODUCTION anchor

**c14 `nonna-italiana`** — casting round 2, run
[`casting/runs/20261130T155009Z-open`](../runs/20261130T155009Z-open/manifest.json),
Sana `Efficient-Large-Model/Sana_1600M_1024px_diffusers` @ `ac0da2ff`, seed 7,
1024×1024, 20 steps, guidance 4.5. Frozen as [`anchor-open.png`](anchor-open.png)
on 2026-11-30, **confirmed on 2026-12-01 after round 3** (see below).

### Why (the casting director's verdict)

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

### Round 3 open re-run: the v2 anchor CONFIRMED

Brief v3 re-ran the open leg (run `20261201T135656Z-open`). The director
reviewed the new c24 `nonna-italiana` and **rejected it**, keeping the v2
anchor:

- the v3 face has an **eye-convergence artifact** — it fails the brief's own
  selection criterion *“no anatomy artifacts (faces must be unambiguous)”*;
- the hairstyle reads *too neat*, and the design *too generic* — “a common
  comic character”, while the v2 nonna has the originality of an auteur comic.

The open design loop therefore **converged at v2**: `anchor-open.png` is both
the production anchor and leg A of the A/B.

## Leg B (frontier) — winner for the A/B

**c24 `nonna-italiana`** — brief v3, run
[`casting/runs/20261201T133926Z-frontier`](../runs/20261201T133926Z-frontier/manifest.json),
`gpt-image-2.6-sunburst` via the OpenAI images API, quality medium, no seed
(pinned by model + quality + prompt). Frozen as
[`anchor-frontier.png`](anchor-frontier.png) on 2026-12-01
(sha256 `d09493f5…`, verified against the run file).

The road here is part of the record: the **v2 frontier sheet was rejected**
(on-brief but off-brand — heavier builds, a semi-realistic nonna; root cause:
the brand “cartoon, comic” was never an instruction, and Sana's cartoon
softness was small-model bias). Brief v3 made the brand explicit; the v3
frontier nonna is the first frontier render the director accepts (“mi convince
per il test A/B”).

## The A/B — one recorded deviation

The two anchors come from **different brief vintages** (open: v2; frontier:
v3). This is deliberate and recorded: each leg yields its **best
director-accepted anchor**. The v3 open candidate failed the selection
criteria, so the v2 open remains its leg's converged winner; forcing
same-brief anchors would have shipped a known-flawed reference. What the
downstream measurement compares is generator-vs-generator **identity
survival** on the two best available nonnas; the production choice belongs to
the director once the data is in.

## Runner-ups (recorded for a future cast expansion)

- Open v2: c12 `handlebar-laugh-fullbody` (complete male anchor; toque part of
  his look), c13 `nonnetto-close` (tender-brand option), c15
  `freckles-goofy` (natural second character — the apprentice).
- Frontier v3: c26 `maestro-comico` (the comically drooping toque finally
  materialized; superb skeptical eyebrow) and c25 `freckles-goofy` — both
  noted as **lacking Italian somatic markers**: if they ever enter the cast,
  the traits must be written explicitly (the nonna lesson: brand = explicit
  tokens).

## Motion spec (per-recipe clips) — revised 2026-12-13

The round-1 spec — "silly pirouette + a theatrical dish-presenting bow" — is
retired: it predates the anchor and does not suit the nonna. The clip is now
a keyframe path, 5 seconds: close-up of the dish → the camera pulls back →
the nonna enters the frame and bows gently, in motion (never a static pose,
never theatrical). The animation language is 2d auteur cut-out, in the
spirit of Gianini & Luzzati's *Pulcinella* (1973 — their Oscar-nominated
short, animated to Rossini's *Il turco in Italia*). Motion lives in the
per-recipe motion prompts, never in the anchor reference itself.
