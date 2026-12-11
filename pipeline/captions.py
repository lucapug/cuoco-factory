"""The captions of the spoken line: Italian and English, timed by the WAV.

The voice is Italian — it is the character's identity — but the assets are
shared with an international audience, so the default caption is the English
one (it will be burned into the shared assets when the clip step comes) and
the Italian caption travels with it in the record's trace, for accessibility.
The texts come from elsewhere: the Italian one is the record's own
`voice_line`, the English one the planner's `caption_en`.

The timing is read, not guessed: one cue, from the first sample to the last of
the WAV the voice Job wrote. The same WAV always gives the same subtitles.
"""

import wave
from pathlib import Path


def wav_seconds(path: str | Path) -> float:
    """The duration of a WAV file, from its header: frames / frame rate."""
    with wave.open(str(path), "rb") as wav:
        return round(wav.getnframes() / wav.getframerate(), 3)


def srt_time(seconds: float) -> str:
    """An SRT timestamp, to the millisecond: 00:00:01,400"""
    hours, rest = divmod(round(seconds * 1000), 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    secs, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def srt(text: str, seconds: float) -> str:
    """One cue: `text` from the start of the voice line to its end, `seconds` later."""
    return f"1\n00:00:00,000 --> {srt_time(seconds)}\n{text}\n"
