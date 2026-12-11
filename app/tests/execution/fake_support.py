"""Test-local observations of the fake's preparation, session, and mapper."""

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

import pytest

from agent_playbook.execution.adapters.fake import (
    FakeAdapter,
    _FakeOptions,  # pyright: ignore[reportPrivateUsage]
    _FakeSession,  # pyright: ignore[reportPrivateUsage]
    _FakeToolBinding,  # pyright: ignore[reportPrivateUsage]
)
from agent_playbook.execution.adapters.fake_mapper import (
    FakeAssistantMessage,
    FakeEventMapper,
    FakeMessage,
    FakeOutcome,
    FakeToolResult,
    FakeToolUseBlock,
)
from agent_playbook.execution.contracts.event_handler import EventHandler
from agent_playbook.execution.contracts.execution_adapter import ToolResolutionError
from agent_playbook.execution.events import (
    AgentEvent,
    ExecutionFinished,
    ExecutionStarted,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
    to_json_value,
)
from agent_playbook.execution.harness import Harness
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult
from agent_playbook.execution.tool_settings import ToolRequest


@dataclass
class FakeProbe:
    entries: list[ExecutionRequest] = field(default_factory=list[ExecutionRequest])
    returns: list[ExecutionResult] = field(default_factory=list[ExecutionResult])
    failures: list[BaseException] = field(default_factory=list[BaseException])
    declarations: list[ToolRequest] = field(default_factory=list[ToolRequest])
    resolution_errors: list[ToolResolutionError] = field(
        default_factory=list[ToolResolutionError]
    )
    sessions: list[_FakeSession] = field(default_factory=list[_FakeSession])
    releases: list[_FakeSession] = field(default_factory=list[_FakeSession])
    messages: list[FakeMessage] = field(default_factory=list[FakeMessage])
    mapped: list[list[AgentEvent]] = field(default_factory=list[list[AgentEvent]])
    attempts: list[tuple[_FakeSession, FakeToolUseBlock]] = field(
        default_factory=list[tuple[_FakeSession, FakeToolUseBlock]]
    )
    timeline: list[str] = field(default_factory=list[str])
    before_resolve: Callable[[ToolRequest], None] | None = None
    before_start: Callable[[_FakeOptions], Awaitable[None]] | None = None
    cleanup_error: BaseException | None = None
    unsupported_scope: ToolRequest | None = None
    transform_message: Callable[[FakeMessage], FakeMessage] | None = None

    def install(self, monkeypatch: pytest.MonkeyPatch) -> None:
        run = FakeAdapter.run
        resolve = FakeAdapter.resolve_tool
        start = FakeAdapter._start_session  # pyright: ignore[reportPrivateUsage]
        close = _FakeSession.close
        check = _FakeSession.blocking_reason
        map_message = FakeEventMapper.map

        async def record_run(
            adapter: FakeAdapter, request: ExecutionRequest, *, on_event: EventHandler
        ) -> ExecutionResult:
            self.entries.append(request)
            self.timeline.append("adapter entered")
            try:
                result = await run(adapter, request, on_event=on_event)
            except BaseException as error:
                self.failures.append(error)
                raise
            self.returns.append(result)
            self.timeline.append("adapter returned")
            return result

        def record_resolution(
            adapter: FakeAdapter, declaration: ToolRequest
        ) -> _FakeToolBinding:
            self.declarations.append(declaration)
            if self.before_resolve is not None:
                self.before_resolve(declaration)
            try:
                if declaration is self.unsupported_scope:
                    raise ToolResolutionError(
                        f"FakeAdapter cannot enforce scope for {declaration!r}"
                    )
                return resolve(adapter, declaration)
            except ToolResolutionError as error:
                self.resolution_errors.append(error)
                raise

        async def record_start(
            adapter: FakeAdapter, options: _FakeOptions
        ) -> _FakeSession:
            if self.before_start is not None:
                await self.before_start(options)
            session = await start(adapter, options)
            self.sessions.append(session)
            self.timeline.append("session started")
            return session

        def record_close(session: _FakeSession) -> None:
            self.releases.append(session)
            self.timeline.append("session closed")
            close(session)
            if self.cleanup_error is not None:
                raise self.cleanup_error

        def record_check(session: _FakeSession, call: FakeToolUseBlock) -> str | None:
            self.attempts.append((session, call))
            return check(session, call)

        def record_map(
            mapper: FakeEventMapper, message: FakeMessage
        ) -> list[AgentEvent]:
            if self.transform_message is not None:
                message = self.transform_message(message)
            self.messages.append(message)
            events = map_message(mapper, message)
            self.mapped.append(events)
            return events

        monkeypatch.setattr(FakeAdapter, "run", record_run)
        monkeypatch.setattr(FakeAdapter, "resolve_tool", record_resolution)
        monkeypatch.setattr(FakeAdapter, "_start_session", record_start)
        monkeypatch.setattr(_FakeSession, "close", record_close)
        monkeypatch.setattr(_FakeSession, "blocking_reason", record_check)
        monkeypatch.setattr(FakeEventMapper, "map", record_map)


@dataclass
class Recorder:
    events: list[AgentEvent] = field(default_factory=list[AgentEvent])

    async def handle(self, event: AgentEvent) -> None:
        self.events.append(event)

    def pairs(self) -> list[tuple[ToolCallObserved, ToolResultObserved]]:
        tool_events = [
            event
            for event in self.events
            if isinstance(event, (ToolCallObserved, ToolResultObserved))
        ]
        assert len(tool_events) % 2 == 0
        pairs: list[tuple[ToolCallObserved, ToolResultObserved]] = []
        for index in range(0, len(tool_events), 2):
            call, result = tool_events[index : index + 2]
            assert isinstance(call, ToolCallObserved)
            assert isinstance(result, ToolResultObserved)
            assert call.tool_call_id == result.tool_call_id == f"call-{index // 2 + 1}"
            pairs.append((call, result))
        return pairs

    def assert_finished(self, result: ExecutionResult) -> None:
        assert self.events[0] == ExecutionStarted()
        assert sum(isinstance(event, ExecutionStarted) for event in self.events) == 1
        assert sum(isinstance(event, ExecutionFinished) for event in self.events) == 1
        finish = self.events[-1]
        assert isinstance(finish, ExecutionFinished)
        assert finish.result is result

    def assert_no_finish(self) -> None:
        assert self.events[0] == ExecutionStarted()
        assert sum(isinstance(event, ExecutionStarted) for event in self.events) == 1
        assert all(not isinstance(event, ExecutionFinished) for event in self.events)


def run_fake(
    adapter: FakeAdapter, request: ExecutionRequest
) -> tuple[Recorder, ExecutionResult]:
    recorder = Recorder()
    result = asyncio.run(Harness(adapter).run(request, on_event=recorder.handle))
    recorder.assert_finished(result)
    return recorder, result


def assert_mapped_actions(
    messages: list[FakeMessage], recorder: Recorder, tool_names: list[str]
) -> None:
    assistant_messages = [
        message for message in messages if isinstance(message, FakeAssistantMessage)
    ]
    result_messages = [
        message for message in messages if isinstance(message, FakeToolResult)
    ]
    pairs = recorder.pairs()
    assert (
        len(assistant_messages) == len(result_messages) == len(pairs) == len(tool_names)
    )
    for assistant, native_result, (call, result), name in zip(
        assistant_messages, result_messages, pairs, tool_names, strict=True
    ):
        (use,) = [
            block for block in assistant.blocks if isinstance(block, FakeToolUseBlock)
        ]
        assert (
            use.call_id
            == call.tool_call_id
            == native_result.call_id
            == result.tool_call_id
        )
        assert use.tool_name == call.tool_name == name
        assert use.input == to_json_value(call.input)
        assert native_result.output == to_json_value(result.output)
        assert native_result.outcome is FakeOutcome.SUCCESS
        assert result.status is ToolStatus.SUCCEEDED
    text = [event for event in recorder.events if isinstance(event, TextProduced)]
    assert text == (
        [TextProduced("text-1", "Starting the scripted actions.")] if tool_names else []
    )
