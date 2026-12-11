"""The captions, tested offline: no agent, no LLM, no GPU.

The spoken line is captioned in Italian (the record's own voice line) and in
English (the planner's), timed by the WAV: one cue, as long as the voice.

    .venv/bin/python -m pipeline.test_captions
"""

import json
import tempfile
import wave
from pathlib import Path

from pydantic import ValidationError

from pipeline.captions import srt, srt_time, wav_seconds
from pipeline.planner import PlannerPlan
from pipeline.recipe_card import Card, Dish
from pipeline.trace import build_trace

VOICE_LINE = "La nonna non sbaglia mai!"
CAPTION_EN = "Grandma is never wrong!"


def plan(caption_en: str = CAPTION_EN) -> PlannerPlan:
    return PlannerPlan(
        dish_prompt="a custard tart",
        motion_prompt="steam rises",
        negative_prompt="",
        caption_en=caption_en,
    )


def silent_wav(path: Path, frames: int, rate: int = 24000) -> Path:
    """A WAV of silence, `frames` frames long: all the timing is in its header."""
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(bytes(2 * frames))
    return path


def test_srt() -> None:
    assert srt_time(1.4) == "00:00:01,400"
    assert srt_time(61.2346) == "00:01:01,235"  # to the millisecond
    assert srt_time(3661) == "01:01:01,000"
    assert srt(CAPTION_EN, 1.4) == f"1\n00:00:00,000 --> 00:00:01,400\n{CAPTION_EN}\n"


def test_captions() -> None:
    # the caption is one non-empty line: anything else is refused
    for bad in ("  ", "Grandma\nis never wrong!"):
        try:
            plan(caption_en=bad)
        except ValidationError:
            pass
        else:
            raise AssertionError(f"caption_en {bad!r} should be refused")

    card = Card(record={"recipe": "torta della nonna", "voice_line": VOICE_LINE}, run_id="test")

    # before the plan: no captions yet
    assert card.captions() is None

    # the plan gives both texts, English as the default; no timing without a voice
    card.plan = plan()
    assert card.captions() == {"default": "en", "it": VOICE_LINE, "en": CAPTION_EN}

    with tempfile.TemporaryDirectory() as tmp:
        # the voice gives the timing: read from the WAV, the same for both languages
        card.voice = str(silent_wav(Path(tmp) / "voice.wav", frames=33600))  # 1.4 s at 24 kHz
        assert wav_seconds(card.voice) == 1.4
        block = card.captions()
        assert block["duration_s"] == 1.4
        assert block["srt_en"] == srt(CAPTION_EN, 1.4)
        assert block["srt_it"] == srt(VOICE_LINE, 1.4)

        # the trace carries it all, as JSON: the captions and each option's seed
        card.dishes.append(
            Dish(path=f"{tmp}/dish_seed7.png", prompt="a custard tart", seed=7, batch=1)
        )
        trace = json.loads(json.dumps(build_trace(card, "test")))
        assert trace["captions"] == block
        assert trace["dishes"] == [
            {
                "batch": 1,
                "seed": 7,
                "path": "dish_seed7.png",
                "prompt": "a custard tart",
                "verdict": None,  # not reviewed yet
                "problems": None,
                "fix": None,
            }
        ]


if __name__ == "__main__":
    test_srt()
    test_captions()
    print("caption tests: all OK")
