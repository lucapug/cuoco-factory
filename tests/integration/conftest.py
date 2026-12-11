"""The factory as the integration tests drive it: real agents, scripted models, faked GPU.

The real agents run — planner, judge and media agent, with their real tools,
gates and trace — on models that answer from a script, so no call leaves the
process. The GPU and Job fakes come from the parent folder's conftest. The
`factory` fixture puts the two sides together and makes the same call
scripts/run_041.py makes.
"""

import asyncio
from dataclasses import dataclass

import pytest
from pydantic_ai.messages import (
    BinaryContent,
    ModelRequest,
    ModelResponse,
    TextPart,
    ToolCallPart,
    ToolReturnPart,
)
from pydantic_ai.models.function import FunctionModel

from pipeline import judge, planner
from pipeline.agent import media_agent
from pipeline.recipe_card import Card

RETRY = {  # what the judge says when it refuses an option
    "verdict": "RETRY",
    "problems": ["Missing pine nuts: the top only shows powdered sugar."],
    "fix": "add slim ivory pine nuts studded into the crust",
}
PASS = {"verdict": "PASS", "problems": [], "fix": ""}


class ScriptedLLM:
    """The models that play the three agents."""

    def __init__(self, monkeypatch, plan):
        self.plan = plan  # what the scripted planner writes
        self.calls: list[str] = []  # every model call, in order, across the three agents
        self.verdicts: list[str] = []  # the judge's script, used up as it reviews
        self.images_shown: list[bytes] = []  # the image bytes the judge was shown
        # where the pipeline builds its models, it now builds a scripted one
        monkeypatch.setattr(planner, "lesson_model", lambda: self._a_model(self._planner))
        monkeypatch.setattr(
            judge, "token_factory_model", lambda model_name: self._a_model(self._judge)
        )

    @staticmethod
    def _a_model(function) -> FunctionModel:
        return FunctionModel(function, model_name="scripted")

    # the planner always writes the plan of the test
    def _planner(self, messages, info) -> ModelResponse:
        self.calls.append("planner")
        return ModelResponse(parts=[ToolCallPart("final_result", self.plan.model_dump())])

    def judge_answers(self, *verdicts: str) -> None:
        """The judge's verdicts, one per review, in order."""
        self.verdicts = list(verdicts)

    def _judge(self, messages, info) -> ModelResponse:
        if not self.verdicts:
            raise AssertionError("the judge was asked more times than its script says")
        # the judge is shown the rendered file itself, never its path
        self.images_shown.append(
            next(
                item.data
                for message in reversed(messages)
                if isinstance(message, ModelRequest)
                for part in message.parts
                if not isinstance(part.content, str)  # the user's prompt: a text and the image
                for item in part.content
                if isinstance(item, BinaryContent)
            )
        )
        verdict = self.verdicts.pop(0)
        self.calls.append(f"judge:{verdict}")
        review = PASS if verdict == "PASS" else RETRY
        return ModelResponse(parts=[ToolCallPart("final_result", review)])

    def plays_the_media_agent(self, steps: list[tuple[str, dict]]) -> FunctionModel:
        """A model that plays the media agent: one tool call per step, then an answer."""

        def agent(messages, info) -> ModelResponse:
            made = sum(
                1
                for message in messages
                if isinstance(message, ModelResponse)
                for part in message.parts
                if isinstance(part, ToolCallPart)
            )
            if made == len(steps):  # the script is over: the agent answers
                return ModelResponse(parts=[TextPart("done")])
            name, arguments = steps[made]
            self.calls.append(f"agent:{name}")
            return ModelResponse(parts=[ToolCallPart(name, arguments)])

        return self._a_model(agent)


@dataclass
class Run:
    """What a run left behind: its ledger, the agent's result, what the fakes saw."""

    card: Card
    result: object  # what media_agent.run returned: .output is the agent's answer
    events: list[str]  # what the run did, in order: the endpoint, each render, the voice
    renders: list[tuple[str, int]]  # (prompt, seed) of every render
    spoken: list[str]  # what the voice Job was asked to speak
    calls: list[str]  # every model call, across the three agents
    images_shown: list[bytes]  # the image bytes the judge was shown

    def answers_to(self, tool: str) -> list:
        """What one tool answered to the agent during the run, in order."""
        return [
            part.content
            for message in self.result.all_messages()
            if isinstance(message, ModelRequest)
            for part in message.parts
            if isinstance(part, ToolReturnPart) and part.tool_name == tool
        ]


class OfflineFactory:
    """The factory with everything outside the process scripted or faked.

    `record` is the row of data/recipes_100.csv the run works on, `prompt` is
    the dish prompt the scripted planner writes for it.
    """

    def __init__(self, record, prompt, media_dir, llm: ScriptedLLM, events, renders, spoken):
        self.record = record
        self.prompt = prompt
        self.media_dir = media_dir
        self._llm = llm
        self._events, self._renders, self._spoken = events, renders, spoken

    def play(self, steps: list[tuple[str, dict]], judge: str = "") -> Run:
        """The media agent plays `steps` — one tool call each, in order — on
        the record. The judge answers with `judge`: its verdicts, one per
        review, separated by spaces."""
        self._llm.judge_answers(*judge.split())
        card = Card(record=self.record, run_id="test-run", media_dir=self.media_dir)
        result = asyncio.run(
            media_agent.run(
                f"Make the media assets for recipe {self.record['id']}.",
                deps=card,
                model=self._llm.plays_the_media_agent(steps),
            )
        )
        return Run(
            card, result, self._events, self._renders, self._spoken, self._llm.calls,
            self._llm.images_shown,
        )


@pytest.fixture
def scripted_llm(monkeypatch, plan) -> ScriptedLLM:
    return ScriptedLLM(monkeypatch, plan)


@pytest.fixture
def factory(record, prompt, media_dir, events, warm_endpoint, generator, voice_jobs, scripted_llm):
    """The factory, offline. A test plays a script and reads what the run left behind."""
    return OfflineFactory(
        record, prompt, media_dir, scripted_llm, events, generator.renders, voice_jobs
    )
