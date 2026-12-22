"""The fakes the tests use for what the pipeline reaches outside itself.

Two boundaries are replaced, and nothing else: the GPU side (endpoint,
generator, voice Job, bucket copy) and the LLM side (planner, judge). Every
fake is installed with pytest's monkeypatch, which puts the real thing back
after the test, so tests never see each other's fakes.

`events` is a shared log of what the fakes were asked to do, in order: a test
reads it to check the sequence of a run (the endpoint stops before the voice
Job starts, for instance).
"""

import csv
import json
import time
import wave
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from pipeline import agent, gpu_tools, gpu_utils, settings
from pipeline.canon import dish_prompt_for
from pipeline.judge import Review
from pipeline.planner import PlannerPlan

PLAN = PlannerPlan(
    motion_prompt="steam rises",
    negative_prompt="pine branches",
    caption_en="Grandma is never wrong!",
)


@pytest.fixture
def events() -> list[str]:
    return []


@pytest.fixture
def record() -> dict:
    """One row of the real records file: 041, torta della nonna."""
    with open(settings.ROOT / "data" / "recipes_100.csv", newline="") as f:
        return next(row for row in csv.DictReader(f) if row["id"] == "041")


@pytest.fixture
def plan() -> PlannerPlan:
    return PLAN.model_copy(deep=True)


@pytest.fixture
def prompt(record) -> str:
    """The dish prompt of the record: its component canon under the series style."""
    return dish_prompt_for(record)


@pytest.fixture
def media_dir(tmp_path) -> Path:
    return tmp_path / "media"


@pytest.fixture(autouse=True)
def clean_ledgers():
    """Costs, GPU events and prices are module-level ledgers: each test starts
    and ends with them as the repository has them."""
    pinned = gpu_tools.ENDPOINT_PRICE, gpu_tools.JOB_PRICE, dict(gpu_tools.PRICES)
    gpu_tools.GPU_EVENTS.clear()
    gpu_utils.costs.clear()
    yield
    gpu_tools.GPU_EVENTS.clear()
    gpu_utils.costs.clear()
    gpu_tools.ENDPOINT_PRICE, gpu_tools.JOB_PRICE = pinned[0], pinned[1]
    gpu_tools.PRICES.clear()
    gpu_tools.PRICES.update(pinned[2])


# --- the GPU side -------------------------------------------------------------------------


class FakeEndpoint:
    """A dish endpoint that is up: the generator takes its URL and token from it."""

    id = "endpoint-fake"
    url = "http://dish-endpoint"
    token = "fake"
    status = "RUNNING"

    def __init__(self, events: list[str]):
        self.events = events

    def wait(self, *args, until=None, **kwargs):
        # a wait reads as "ready", unless it is the wait for the stop to end
        self.events.append("endpoint:stopped" if until == "stopped" else "endpoint:ready")

    def stop(self):
        self.events.append("endpoint:stop")


class FakeGenerator:
    """Stands in for ImageGenerator: writes a tiny real PNG per render, remembers each one."""

    renders = []  # (prompt, seed) of every render, in order
    events = []  # the run's shared log: set per test by the `generator` fixture
    last = None  # the instance made last, to read its settings from

    def __init__(self, endpoint, model, **kwargs):
        self.kwargs = kwargs
        FakeGenerator.last = self

    def generate_image_tool(self, prompt, prefix="sana", seed=None):
        FakeGenerator.renders.append((prompt, seed))
        FakeGenerator.events.append(f"render:{seed}")
        path = Path(self.kwargs["out_dir"]) / f"{prefix}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (8, 8), "white").save(path)
        return str(path)


def write_silence(path: Path, frames: int = 33600, rate: int = 24000) -> Path:
    """A WAV of silence: all the timing is in its header (33600 frames at 24 kHz = 1.4 s)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(bytes(2 * frames))
    return path


@pytest.fixture
def voice_wav(tmp_path):
    """Writes a 1.4 s WAV of silence into the test's folder and returns its path."""

    def write(name: str = "voice.wav") -> Path:
        return write_silence(tmp_path / name)

    return write


@pytest.fixture
def warm_endpoint(monkeypatch, events) -> FakeEndpoint:
    """A dish endpoint that is already running: no CLI, no waiting."""
    endpoint = FakeEndpoint(events)
    monkeypatch.setattr(gpu_tools, "endpoints", {"sana": endpoint})
    monkeypatch.setattr(gpu_tools, "running_since", {"sana": time.monotonic()})
    monkeypatch.setattr(gpu_tools, "platforms", {})
    monkeypatch.setattr(gpu_tools, "endpoint_state", lambda endpoint_id: "RUNNING")
    monkeypatch.setattr(gpu_tools, "gpu_platform", lambda kind, resource_id: "gpu-fake")
    return endpoint


@pytest.fixture
def generator(monkeypatch, events) -> type[FakeGenerator]:
    """ImageGenerator, faked. Its `renders` is the list of (prompt, seed), fresh for the test."""
    monkeypatch.setattr(gpu_tools, "ImageGenerator", FakeGenerator)
    monkeypatch.setattr(FakeGenerator, "renders", [])
    monkeypatch.setattr(FakeGenerator, "events", events)
    return FakeGenerator


@pytest.fixture
def voice_jobs(monkeypatch, events) -> list[str]:
    """run_voice_job, faked: writes a 1.4 s WAV of silence and the request it was
    asked with, like the real one does. The list is what it was asked to speak."""
    spoken = []

    def run(text, run_id, media_dir):
        spoken.append(text)
        events.append(f"voice:{text}")
        media_dir.mkdir(parents=True, exist_ok=True)
        (media_dir / "voice-fake-request.json").write_text(json.dumps({"text": text}))
        return str(write_silence(media_dir / "voice-fake.wav"))

    monkeypatch.setattr(gpu_tools, "run_voice_job", run)
    return spoken


# --- the LLM side --------------------------------------------------------------------------


class FakeJudge:
    """Stands in for the judge call: answers from a script, counts its calls."""

    def __init__(self, *verdicts: str):
        self.verdicts = list(verdicts)
        self.calls = []

    async def __call__(self, judge_agent, image, **kwargs):
        self.calls.append(str(image))
        verdict = self.verdicts.pop(0)
        retry = verdict == "RETRY"  # a RETRY has to say what to change
        return SimpleNamespace(
            output=Review(
                verdict=verdict,
                problems=["no pine nuts visible"] if retry else [],
                fix="add slim pine nuts on the crust" if retry else "",
            )
        )


@pytest.fixture
def scripted_judge(monkeypatch):
    """A factory: scripted_judge("RETRY", "PASS") makes the judge answer in that order."""

    def make(*verdicts: str) -> FakeJudge:
        judge = FakeJudge(*verdicts)
        monkeypatch.setattr(agent, "judge", judge)
        return judge

    return make
