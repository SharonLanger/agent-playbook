"""Standalone role acceptance through the shared harness (M3-T01–T04)."""

import asyncio
from io import StringIO

import pytest

from agent_playbook.agents.agent import Agent
from agent_playbook.agents.demo import DemoAgent
from agent_playbook.execution.adapters.fake import FakeAction, FakeAdapter
from agent_playbook.execution.contracts.event_handler import EventHandler
from agent_playbook.execution.contracts.execution_adapter import (
    ExecutionAdapter,
    ToolResolutionError,
)
from agent_playbook.execution.events import (
    AgentEvent,
    ExecutionFinished,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
)
from agent_playbook.execution.harness import Harness
from agent_playbook.execution.permissions import PermissionSettings
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult, ExecutionStatus
from agent_playbook.execution.settings import ExecutionSettings
from agent_playbook.execution.tool_settings import ToolRequest

_TASK = "Read docs/intro.md and docs/setup.md."
_ACTIONS = (
    FakeAction("read_file", input={"path": "docs/intro.md"}),
    FakeAction("read_file", input={"path": "docs/setup.md"}),
)
_FIRST_READ = [
    "DemoAgent started",
    "Starting the scripted actions.",
    "call-1  read_file docs/intro.md",
    "call-1  succeeded",
]
_SECOND_CALL = "call-2  read_file docs/setup.md"
_COMPLETED = [*_FIRST_READ, _SECOND_CALL, "call-2  succeeded", "Finished  completed"]


def test_m3_t01_live_demo_returns_the_finish_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[AgentEvent] = []
    flushed: list[str] = []
    original_handler = DemoAgent.handle_event

    class LiveOutput(StringIO):
        def flush(self) -> None:
            super().flush()
            flushed.append(self.getvalue().splitlines()[-1])

    async def observe(agent: DemoAgent, event: AgentEvent) -> None:
        events.append(event)
        await original_handler(agent, event)

    monkeypatch.setattr(DemoAgent, "handle_event", observe)
    output = LiveOutput()
    agent = DemoAgent(Harness(FakeAdapter(actions=_ACTIONS)), output=output)
    result = asyncio.run(agent.run(ExecutionRequest(_TASK)))

    assert isinstance(agent, Agent)
    assert output.getvalue().splitlines() == _COMPLETED
    assert flushed == _COMPLETED
    assert result == ExecutionResult(ExecutionStatus.COMPLETED)
    assert [event.type for event in events] == [
        "execution_started",
        "text_produced",
        "tool_call_observed",
        "tool_result_observed",
        "tool_call_observed",
        "tool_result_observed",
        "execution_finished",
    ]
    finish = events[-1]
    assert isinstance(finish, ExecutionFinished)
    assert result is finish.result


def test_m3_t01_default_constructor_is_quiet(
    capsys: pytest.CaptureFixture[str],
) -> None:
    agent = DemoAgent(Harness(FakeAdapter(actions=_ACTIONS)))
    result = asyncio.run(agent.run(ExecutionRequest(_TASK)))

    assert result == ExecutionResult(ExecutionStatus.COMPLETED)
    assert capsys.readouterr() == ("", "")


def test_m3_t02_disconnect_leaves_only_the_first_read_visible() -> None:
    output = StringIO()
    agent = DemoAgent(
        Harness(FakeAdapter(actions=_ACTIONS, disconnect_after=1)), output=output
    )

    with pytest.raises(
        ConnectionError, match="Fake session disconnected after 1 actions"
    ):
        asyncio.run(agent.run(ExecutionRequest(_TASK)))

    assert output.getvalue().splitlines() == _FIRST_READ


def test_m3_t03_same_role_uses_each_invocations_permissions() -> None:
    output = StringIO()
    agent = DemoAgent(Harness(FakeAdapter(actions=_ACTIONS)), output=output)
    ordinary = ExecutionRequest(_TASK)
    denied = ExecutionRequest(
        _TASK,
        ExecutionSettings(
            permissions=PermissionSettings(
                disallowed=(ToolRequest("read_file", ("docs/setup.md",)),)
            )
        ),
    )

    async def run_both() -> tuple[ExecutionResult, ExecutionResult]:
        return await agent.run(ordinary), await agent.run(denied)

    first, second = asyncio.run(run_both())

    assert first == ExecutionResult(ExecutionStatus.COMPLETED)
    assert second == ExecutionResult(
        ExecutionStatus.FAILED,
        error="read_file is explicitly denied at 'docs/setup.md'",
    )
    assert output.getvalue().splitlines() == [
        *_COMPLETED,
        *_FIRST_READ,
        _SECOND_CALL,
        "call-2  failed",
        "Finished  failed",
    ]


def test_m3_t04_substituted_adapter_keeps_request_and_result_identity() -> None:
    seen: list[ExecutionRequest] = []
    expected = ExecutionResult(ExecutionStatus.COMPLETED, final_text="Two notes found")

    class SearchAdapter(ExecutionAdapter[str]):
        def resolve_tool(self, request: ToolRequest) -> str:
            if request.tool_id != "lookup":
                raise ToolResolutionError(f"Unsupported tool {request.tool_id}")
            return request.tool_id

        async def run(
            self, request: ExecutionRequest, *, on_event: EventHandler
        ) -> ExecutionResult:
            seen.append(request)
            await on_event(TextProduced("text-lookup", "Checking the note index."))
            await on_event(ToolCallObserved(None, "lookup", {"query": "setup"}))
            await on_event(ToolResultObserved(None, "Two notes", ToolStatus.SUCCEEDED))
            return expected

    request = ExecutionRequest(_TASK)
    output = StringIO()
    result = asyncio.run(
        DemoAgent(Harness(SearchAdapter()), output=output).run(request)
    )

    assert len(seen) == 1 and seen[0] is request
    assert result is expected
    assert result.final_text == "Two notes found"
    assert output.getvalue().splitlines() == [
        "DemoAgent started",
        "Checking the note index.",
        "lookup",
        "succeeded",
        "Finished  completed",
    ]
