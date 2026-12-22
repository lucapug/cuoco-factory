"""The Planner LLM: what stays per record around the dish's canon.

The prompts live in the pipeline, not in the data (docs/proposal.md section 2):
the CSV row carries the recipe facts, the planner writes what the record
needs beyond them. The dish prompt is no longer the planner's: since
2026-12-21 it is the record's component canon, assembled by
pipeline/canon.py. The canon is the director's, reviewed once, and a prompt
rewritten per run would drift from it. The planner DRAFTS that canon
(`make_canon_drafter`, for the director's review) and, per record, writes the
confusions a text-to-image model may have about this dish, the motion prompt
of the clip and the English caption of the voice line. The voice line stays
the record's own `voice_line`, verbatim — the culinary canon is the user's
authority (factory rule 7: Italian, 4-8 words, TTS-safe). Its captions: the
Italian one is that same line, the English one is the planner's
(`caption_en`), because the assets are shared in English.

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
from pipeline.canon import CanonError, format_components, parse_components


class PlannerPlan(BaseModel):
    negative_prompt: str  # recipe-specific negatives only; may be empty
    motion_prompt: str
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
You design part of the generation prompts for one record of an Italian recipe
media factory. The record gives the recipe name, its region and course, its key
ingredients, how it is plated, whether it is hot or cold, and a short Italian
voice line (the voice line is not yours to change).

The image prompt is not yours to write: it is the record's component canon,
assembled elsewhere. Write what the record needs around it:

- negative_prompt: RECIPE-SPECIFIC things the image model may confuse for this dish.
  Think of what a text-to-image model could wrongly draw from this recipe's
  words (for a tart with pine nuts, Sana drew pine-tree branches, so
  "pine branches, fir branches, evergreen branches"). Rules:
  (1) NEVER list an ingredient the dish actually contains — you would push the
  model away from the dish itself; list only what it must NOT substitute.
  (2) Keep it short: a comma-separated list, or an empty string if this dish
  has no likely confusion.
  (3) The factory's global negatives (text, signatures, logos, people) are
  already handled elsewhere — don't repeat them.

- motion_prompt: for the first-last-frame video model that will animate the
  dish into a 5-second clip. The dish image is the clip's first frame; the
  last frame shows the cast nonna beside the dish, bowing gently. Describe
  what happens between the frames: the camera pulls back from the dish
  close-up, the nonna enters the frame and bows — a light, living bow,
  movement all the way through, never a static pose, never theatrical.
  The frames are illustrations, a softly painted storybook scene with the dish
  drawn at its true material and a flat 2d nonna: write motion that suits 2d
  auteur animation (flat moves, paper-cutout energy), not a solid 3d world.
  Five seconds, one simple path.

- caption_en: the English subtitle of the record's voice line. The line is
  spoken in Italian; the viewer reads what it means in English while it plays.
  Translate it faithfully and naturally, in the character's own voice, and as
  short as the line itself. Just the words: no quotes, no stage directions.
""".strip()


def record_text(record: dict) -> str:
    """One CSV row as the planner reads it."""
    return (
        f"recipe: {record['recipe']}\n"
        f"region: {record['region']}\n"
        f"course: {record['course']}\n"
        f"key ingredients: {record['key_ingredients']}\n"
        f"plating: {record['plating']}\n"
        f"served: {'hot' if record['hot'] == 'hot' else 'cold'}\n"
        f"voice line (not yours to change): {record['voice_line']}"
    )


def without_own_ingredients(record: dict, negative_prompt: str) -> str:
    """Safety net on the planner's negatives: they must not contain an
    ingredient the dish itself has — that would push the model away from the
    dish. Strips it by full ingredient phrase: a first-word match would kill
    neighbours too ("pine nuts" would strip "pine branches")."""
    kept = [part.strip() for part in negative_prompt.split(",")]
    for ingredient in record["key_ingredients"].split(";"):
        phrase = ingredient.strip().lower()
        if phrase and phrase in negative_prompt.lower():
            kept = [part for part in kept if phrase not in part.lower()]
            print(f"stripped '{phrase}' from the recipe negatives: the dish contains it")
    return ", ".join(kept)


def make_planner():
    """The planner agent. A fresh one per run keeps the sub-agent stateless."""
    from pydantic_ai import Agent

    return Agent(
        name="planner",
        model=lesson_model(),
        output_type=PlannerPlan,
        instructions=PLANNER_INSTRUCTIONS,
    )


# --- the canon draft: the planner proposes, the director reviews --------------------------


class CanonDraft(BaseModel):
    """The planner's proposal for one record's component canon: the canon
    column's own text. A draft that doesn't parse goes back to the model once."""

    components: str  # "D: ...; D: ...; G: ..."

    @field_validator("components")
    @classmethod
    def parses(cls, value: str) -> str:
        try:
            return format_components(parse_components(value))
        except CanonError as error:
            raise ValueError(str(error)) from error


CANON_INSTRUCTIONS = """
You write the component canon of one record of an Italian recipe media factory:
the finished dish as a short list of its parts, each with the look it has on the
plate. The record gives the recipe name, its region and course, its key
ingredients and how it is plated.

The canon is ONE ordered list, 3 to 5 entries, each starting with its tier:

  D: a defining part — the dish is not this dish without it
  G: a garnish part — the dish is still itself without it

joined with "; " in the `components` field.

Three approved canons, as models of the form:

record: recipe: torta della nonna / toscana, dolce / key ingredients: custard
tart; pine nuts; powdered sugar / plating: wedge slice on a plate
components: D: a round torta della nonna with a golden-brown baked shortcrust
lid and base, the thick pale-golden custard layer visible in the cut side; D:
slim ivory pine nuts studded into the browned crust; G: a light dry dusting of
white icing sugar over the lid; G: a slice cut from the tart

record: recipe: orecchiette alle cime di rapa / puglia, primo / key
ingredients: ear-shaped pasta; green turnip tops; chili; anchovy
components: D: little ear-shaped orecchiette, each piece with a thumb-pressed
hollow and a slightly domed back; D: dark green turnip tops, wilted and glossy,
tossed through the pasta; D: a mounded toss served in a shallow bowl; G:
slivers of melted anchovy glinting amber among the greens; G: thin red chili
rings scattered on top

record: recipe: lagane e ceci / basilicata, primo / key ingredients: wide flat
pasta ribbons; chickpeas; red chili
components: D: lagane, wide flat pasta ribbons broken into shorter pieces like
broad tagliatelle, with lightly rippled edges; D: whole pale-yellow chickpeas
with their skins intact, nestled against the ribbons; G: a whisper of red
chili; G: thick and hearty, a few ribbons lifted with chickpeas resting on the
folds

Rules:
1. The first D entry names the dish, in Italian, with the form that makes it
recognisable: the shape of the pasta, the cut of the meat, the crust.
2. Every entry is a noun phrase with one concrete look detail — a color, a
texture, a shape. Under 20 words.
3. An image model will draw this list and a judge will check the image against
it. Write what IS on the plate, never what isn't: no "no", "without" or "not".
4. D or G: the form of the main ingredient and what the recipe is named after
or known for are D. A condiment, a dusting, a few leaves, chili are G. When in
doubt, G — a missing garnish never rejects a dish.
5. No steam, vapor or heat cues: steam renders badly.
6. Stay with what the record says. This is regional Italian cooking: where the
record doesn't settle a detail, leave the detail out rather than invent it.
7. Order the entries as the eye reads the plate: the main part, what is
tossed through it, what sits on top.
"""


def make_canon_drafter():
    """The agent that proposes a record's canon. Its output is a draft for the
    director's review, never a canon: only the reviewed file reaches the CSV."""
    from pydantic_ai import Agent

    return Agent(
        name="canon_planner",
        model=lesson_model(),
        output_type=CanonDraft,
        instructions=CANON_INSTRUCTIONS,
        retries=2,
    )
