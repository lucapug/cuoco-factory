"""The recipe-book cover: the series' typography plus the visible AI disclosure.

Offline, deterministic, no service calls. The director approves the layout;
the disclosure line closes readiness row 5 (AI Act art. 50, the visible-label
option alongside the metadata already in every mp4).

    uv run python scripts/recipe_cover.py [out.png]
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TITLE_FONT = "/System/Library/Fonts/Supplemental/SnellRoundhand.ttc"
BODY_FONT = "/System/Library/Fonts/Helvetica.ttc"
SUB_FONT = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
SPRITE = ROOT / "casting" / "sprites" / "pose2-colorfix.png"  # clean cutout; pose1 carries a sauce-ring artifact behind the head
W, H = 1024, 1536
PAPER = (246, 243, 238)
INK = (34, 32, 28)
RED = (170, 42, 42)
AI_LINE = "Every dish, voice and motion in this book is AI-generated."


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    target = Path(argv[0]) if argv else ROOT / "runs" / "cover" / "cover.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    print(build(target))


def build(out: Path) -> Path:
    cover = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(cover)

    # the frame: a thin double rule, recipe-card style
    d.rectangle((36, 36, W - 36, H - 36), outline=INK, width=3)
    d.rectangle((48, 48, W - 48, H - 48), outline=INK, width=1)

    # the title: the series' script
    title = ImageFont.truetype(TITLE_FONT, 190)
    d.text((W // 2, 300), "Il Cuoco", font=title, fill=INK, anchor="mm")

    sub = ImageFont.truetype(SUB_FONT, 44)
    d.text((W // 2, 460), "a regional Italian recipe book", font=sub, fill=INK, anchor="mm")

    # the nonna: our sprite, bottom-anchored like in the clips
    sprite = Image.open(SPRITE).convert("RGBA")
    scale = 620 / sprite.height
    sprite = sprite.resize((round(sprite.width * scale), 620), Image.LANCZOS)
    cover.paste(sprite, (W // 2 - sprite.width // 2, H - 420 - sprite.height), sprite)

    # the series line + the visible AI disclosure
    body = ImageFont.truetype(BODY_FONT, 34)
    d.text((W // 2, H - 330), "100 recipes · spoken · animated", font=body, fill=INK, anchor="mm")
    d.line((160, H - 262, W - 160, H - 262), fill=RED, width=2)
    ai = ImageFont.truetype(BODY_FONT, 30)
    d.text((W // 2, H - 210), AI_LINE, font=ai, fill=RED, anchor="mm")

    cover.save(out)
    return out


if __name__ == "__main__":
    main()
