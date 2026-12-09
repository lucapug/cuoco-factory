"""The Planner LLM: turns one recipe record into the pipeline's prompts.

The prompts live in the pipeline, not in the data (docs/proposal.md section 2):
the CSV row carries the recipe facts, the planner writes the prompts. The
voice line stays the record's own `voice_line`, verbatim — the culinary canon
is the user's authority (factory rule 7: Italian, 4-8 words, Kokoro-safe).

FUTURE REFINEMENT — motion_prompt (annotated 2026-12-09, user):
the casting motion spec ("silly pirouette + theatrical dish-presenting bow")
does not suit the nonna character: a deep bow is out. The selected anchor is
also deliberately a 2d-flat character rather than a 3d-solid one, so when the
clip step comes the motion must be written in a 2d-animation language (flat
moves, paper-cutout energy), not in a 3d-body language.
"""

from pydantic import BaseModel

from pipeline import settings
from pipeline.agent_utils import lesson_model


class PlannerPlan(BaseModel):
    dish_prompt: str
    motion_prompt: str
    negative_prompt: str  # recipe-specific negatives only; may be empty


PLANNER_INSTRUCTIONS = f"""
You design the generation prompts for one record of an Italian recipe media
factory. The record gives the recipe name, its region and course, its key
ingredients, how it is plated, whether it is hot or cold, and a short Italian
voice line (the voice line is not yours to change).

Write three prompts:

- dish_prompt: for a text-to-image model. It describes the finished dish, ready
  to eat, composed the way the record's plating says. Keep it in one paragraph.
  Use the style language below VERBATIM as the opening, then describe the dish,
  its ingredients and its plating. Every sentence stays positive: the factory
  passes negations in a separate negative_prompt, so never write "no X" or
  "without X" in the prompt — not even at the end.
  Be concrete about the ingredients' look: name their exact shape and colour
  (for example pine nuts are small, slim and pale ivory — describe them so the
  model doesn't draw almonds or evergreen branches), and describe baked
  surfaces as golden-brown baked pastry, not as exposed filling.

- motion_prompt: for an image-to-video model that will animate the dish image
  into a 5-second clip. Describe what moves: a slow camera drift, steam or
  powdered sugar settling, a garnish falling into place. The image is a flat,
  2d storybook illustration: write motion that suits 2d animation, not a solid
  3d world. Five seconds, one simple action.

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
