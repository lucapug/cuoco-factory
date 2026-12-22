"""The captions: the spoken line in Italian and in English, timed by the WAV.

The Italian caption is the record's own voice line, the English one is the
planner's translation, and the timing is one cue as long as the voice — read
from the WAV, not guessed.
"""

import json

import pytest
from pydantic import ValidationError

from pipeline.captions import srt, srt_time, wav_seconds
from pipeline.judge import Judgement, Review
from pipeline.planner import PlannerPlan
from pipeline.recipe_card import Card, Dish
from pipeline.trace import build_trace

CAPTION_EN = "Grandma is never wrong!"


def test_srt_timestamps_go_to_the_millisecond():
    assert srt_time(1.4) == "00:00:01,400"
    assert srt_time(61.2346) == "00:01:01,235"
    assert srt_time(3661) == "01:01:01,000"


def test_a_cue_lasts_as_long_as_the_voice():
    assert srt(CAPTION_EN, 1.4) == f"1\n00:00:00,000 --> 00:00:01,400\n{CAPTION_EN}\n"


def test_the_duration_is_read_from_the_wav_header(voice_wav):
    assert wav_seconds(voice_wav()) == 1.4  # 33600 frames at 24 kHz


@pytest.mark.parametrize("not_a_caption", ["  ", "Grandma\nis never wrong!"])
def test_a_caption_is_one_non_empty_line(not_a_caption):
    with pytest.raises(ValidationError):
        PlannerPlan(
            motion_prompt="steam rises",
            negative_prompt="",
            caption_en=not_a_caption,
        )


def test_without_a_plan_there_are_no_captions(record, media_dir):
    assert Card(record=record, run_id="test", media_dir=media_dir).captions() is None


def test_the_captions_carry_both_languages_english_by_default(record, plan, media_dir):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)

    # both texts, and no timing yet: there is no voice to time
    assert card.captions() == {"default": "en", "it": record["voice_line"], "en": CAPTION_EN}


def test_the_voice_gives_the_timing(record, plan, media_dir, voice_wav):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    card.voice = str(voice_wav())

    block = card.captions()

    assert block["duration_s"] == 1.4
    assert block["srt_en"] == srt(CAPTION_EN, 1.4)
    assert block["srt_it"] == srt(record["voice_line"], 1.4)


def test_the_trace_carries_the_captions_and_each_option_seed(
    record, plan, prompt, media_dir, voice_wav
):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    option = str(media_dir / "dish_seed7.png")
    card.dishes.append(Dish(path=option, prompt=prompt, seed=7, batch=1))
    card.reviews[option] = Judgement(Review(verdict="PASS", problems=[], fix=""))
    card.voice = str(voice_wav())

    trace = json.loads(json.dumps(build_trace(card, "test")))  # JSON all the way down

    assert trace["captions"] == card.captions()
    assert trace["voice"] == "voice.wav"
    assert trace["dishes"] == [
        {
            "batch": 1,
            "seed": 7,
            "path": "dish_seed7.png",
            "sha256": None,
            "gen_s": None,
            "verdict": "PASS",
            "problems": [],
            "fix": "",
            "garnish_notes": [],
            "judge_ms": None,
            "cached": False,
        }
    ]
