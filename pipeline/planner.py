"""The Planner LLM: turns one recipe record into the pipeline's prompts.

The prompts live in the pipeline, not in the data (docs/proposal.md section 2):
the CSV row carries the recipe facts, the planner writes the prompts. The
voice line stays the record's own `voice_line`, verbatim — the culinary canon
is the user's authority (factory rule 7: Italian, 4-8 words, TTS-safe).
Its captions: the Italian one is that same line, the English one is the
planner's (`caption_en`), because the assets are shared in English.

The clip direction (settled 2026-12-13): the selected anchor is deliberately
a 2d-flat character, so motion is written in a 2d-animation language (flat
moves, paper-cutout energy), never in 3d body language. The clip follows a
keyframe path — dish close-up, camera pulls back, the nonna enters the frame
and bows gently in motion — in the spirit of Gianini & Luzzati's Pulcinella
(1973). The 2026-12-09 casting spec ("silly pirouette + theatrical
dish-presenting bow") is retired.
"""

from pydantic import BaseModel, field_validator

from pipeline import settings
from pipeline.agent_utils import lesson_model


class PlannerPlan(BaseModel):
    dish_prompt: str
    motion_prompt: str
    negative_prompt: str  # recipe-specific negatives only; may be empty
    caption_en: str  # the voice line's English subtitle

    @field_validator("caption_en")
    @classmethod
    def caption_is_one_line(cls, value: str) -> str:
        """A subtitle, not a paragraph: one line, with something to read."""
        value = value.strip()
        if not value or "\n" in value:
            raise ValueError("caption_en must be one non-empty line.")
        return value


PLANNER_INSTRUCTIONS = f"""
You design the generation prompts for one record of an Italian recipe media
factory. The record gives the recipe name, its region and course, its key
ingredients, how it is plated, whether it is hot or cold, and a short Italian
voice line (the voice line is not yours to change).

Write three prompts, and the English caption of the voice line:

- dish_prompt: for a text-to-image model. It describes the finished dish, ready
  to eat, composed the way the record's plating says.
  No steam, vapor or heat cues: steam rendering is unreliable and the judge no
  longer asks for it (director's rule, 2026-12-20) — write the food, not the vapor.
  KEEP IT SHORT: the tuned comparison of 2026-12-09 (runs/
  20261209T154426Z-tune/) showed Sana follows a 2-4 sentence prompt far better
  than a long descriptive paragraph — the short variant got the judge's PASS,
  the long ones drifted into icing or lost the nuts. So: the style language
  below VERBATIM as the opening, then 2-4 tight sentences naming the dish, its
  defining ingredients with one concrete look detail each, and the plating.
  Every sentence stays positive: the factory passes negations in a separate
  negative_prompt, so never write "no X" or "without X" in the prompt — not
  even at the end.
  Target shape (the passing prompt of 041):
  "{{style}}, a wedge of torta della nonna on a cream plate: golden-brown baked
  pastry lid, a light dusting of white icing sugar as dry powder, slim ivory
  pine nuts on the crust, golden custard layer in the cut side. Rustic wooden
  table, warm light."

- motion_prompt: for the first-last-frame video model that will animate the
  dish into a 5-second clip. The dish image is the clip's first frame; the
  last frame shows the cast nonna beside the dish, bowing gently. Describe
  what happens between the frames: the camera pulls back from the dish
  close-up, the nonna enters the frame and bows — a light, living bow,
  movement all the way through, never a static pose, never theatrical.
  The image is a flat, 2d storybook illustration: write motion that suits
  2d auteur animation (flat moves, paper-cutout energy), not a solid 3d
  world. Five seconds, one simple path.

- negative_prompt: RECIPE-SPECIFIC things the model may confuse for this dish.
  Think of what a text-to-image model could wrongly draw from this recipe's
  words (for a tart with pine nuts, Sana drew pine-tree branches, so
  "pine branches, fir branches, evergreen branches"). Rules:
  (1) NEVER list an ingredient the dish actually contains — you would push the
  model away from the dish itself; list only what it must NOT substitute.
  (2) Keep it short: a comma-separated list, or an empty string if this dish
  has no likely confusion.
  (3) The factory's global negatives (text, logos, people, photographic) are
  already handled elsewhere — don't repeat them.

- caption_en: the English subtitle of the record's voice line. The line is
  spoken in Italian; the viewer reads what it means in English while it plays.
  Translate it faithfully and naturally, in the character's own voice, and as
  short as the line itself. Just the words: no quotes, no stage directions.

Style language for dish_prompt (keep verbatim):
{settings.STYLE_PREFIX}
""".strip()


def make_planner():
    """The planner agent. A fresh one per run keeps the sub-agent stateless."""
    from pydantic_ai import Agent

    return Agent(
        name="planner",
        model=lesson_model(),
        output_type=PlannerPlan,
        instructions=PLANNER_INSTRUCTIONS,
    )
