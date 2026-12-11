"""Stage 04 M2 lifecycle, delivery and failure precedence."""

import asyncio
from dataclasses import dataclass
from traceback import extract_tb
from typing import assert_type

import pytest

from agent_playbook.execution.adapters.fake import FakeAction, FakeAdapter
from agent_playbook.execution.adapters.fake_mapper import (
    FakeAssistantMessage,
    FakeMessage,
    FakeMetadata,
    FakeOutcome,
    FakeTextBlock,
    FakeToolResult,
    FakeToolUseBlock,
)
from agent_playbook.execution.contracts.event_handler import EventHandler
from agent_playbook.execution.contracts.execution_adapter import ExecutionAdapter
from agent_playbook.execution.events import (
    AgentEvent,
    ExecutionFinished,
    ExecutionStarted,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
)
from agent_playbook.execution.harness import Harness
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult, ExecutionStatus
from agent_playbook.execution.settings import ExecutionSettings
from agent_playbook.execution.tool_settings import ToolRequest, ToolSettings
from tests.execution.fake_support import (
    FakeProbe,
    Recorder,
    assert_mapped_actions,
    run_fake,
)


@dataclass(frozen=True)
class OtherBinding:
    key: int


class OtherAdapter(ExecutionAdapter[OtherBinding]):
    def __init__(self) -> None:
        self.entries: list[tuple[ExecutionRequest, EventHandler]] = []
        self.event = TextProduced("other-adapter", "Sentinel response")
        self.result = ExecutionResult(
            ExecutionStatus.COMPLETED, final_text="Other result"
        )

    def resolve_tool(self, request: ToolRequest) -> OtherBinding:
        pytest.fail("Only the adapter should prepare its invocation")

    async def run(
        self, request: ExecutionRequest, *, on_event: EventHandler
    ) -> ExecutionResult:
        self.entries.append((request, on_event))
        await on_event(self.event)
        return self.result


def test_t01_typed_harness_with_a_different_adapter() -> None:
    adapter = OtherAdapter()
    harness = assert_type(Harness(adapter), Harness[OtherBinding])
    request = ExecutionRequest(
        "Answer directly", ExecutionSettings(tools=ToolSettings(()))
    )
    recorder = Recorder()
    callback = recorder.handle

    result = asyncio.run(harness.run(request, on_event=callback))

    assert len(adapter.entries) == 1
    received_request, received_callback = adapter.entries[0]
    assert received_request is request
    assert received_callback is callback
    assert recorder.events == [
        ExecutionStarted(),
        adapter.event,
        ExecutionFinished(result),
    ]
    assert result is adapter.result
    recorder.assert_finished(result)


def test_t01_one_read_uses_concrete_combined_message(fake_probe: FakeProbe) -> None:
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction("read_file")]), ExecutionRequest("Read")
    )
    assert fake_probe.messages == [
        FakeMetadata("session_started"),
        FakeAssistantMessage(
            (
                FakeTextBlock("text-1", "Starting the scripted actions."),
                FakeToolUseBlock("call-1", "read_file", {"path": "docs/example.md"}),
            )
        ),
        FakeToolResult("read_file completed", FakeOutcome.SUCCESS, "call-1"),
    ]
    text = TextProduced("text-1", "Starting the scripted actions.")
    call = ToolCallObserved("call-1", "read_file", {"path": "docs/example.md"})
    observation = ToolResultObserved(
        "call-1", "read_file completed", ToolStatus.SUCCEEDED
    )
    assert fake_probe.mapped == [[], [text, call], [observation]]
    assert recorder.events == [
        ExecutionStarted(),
        text,
        call,
        observation,
        ExecutionFinished(result),
    ]
    for delivered, mapped in zip(
        recorder.events[1:-1],
        [event for batch in fake_probe.mapped for event in batch],
        strict=True,
    ):
        assert delivered is mapped
    assert fake_probe.returns[0] is result


@pytest.mark.parametrize(
    ("configured", "expected"),
    [
        pytest.param(None, ExecutionResult(ExecutionStatus.COMPLETED), id="default"),
        pytest.param(
            ExecutionResult(
                ExecutionStatus.COMPLETED, final_text="All five documents reviewed."
            ),
            ExecutionResult(
                ExecutionStatus.COMPLETED, final_text="All five documents reviewed."
            ),
            id="explicit-success",
        ),
        pytest.param(
            ExecutionResult(
                ExecutionStatus.FAILED,
                error="Required section missing from all five documents.",
            ),
            ExecutionResult(
                ExecutionStatus.FAILED,
                error="Required section missing from all five documents.",
            ),
            id="returned-failure",
        ),
    ],
)
def test_t01_five_successful_reads_with_each_final_result(
    fake_probe: FakeProbe, configured: ExecutionResult | None, expected: ExecutionResult
) -> None:
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction("read_file")] * 5, result=configured),
        ExecutionRequest("Review documents"),
    )
    assert_mapped_actions(fake_probe.messages, recorder, ["read_file"] * 5)
    assert result == expected
    if configured is not None:
        assert result is configured


def test_t01_empty_default_has_only_lifecycle_events(fake_probe: FakeProbe) -> None:
    recorder, result = run_fake(
        FakeAdapter(actions=()), ExecutionRequest("Answer directly")
    )
    assert result == ExecutionResult(ExecutionStatus.COMPLETED)
    assert recorder.events == [ExecutionStarted(), ExecutionFinished(result)]
    assert fake_probe.mapped == [[]]
    assert len(fake_probe.sessions) == 1
    assert fake_probe.releases == fake_probe.sessions


def test_t01_awaits_start_before_entry_and_finish_before_return(
    fake_probe: FakeProbe,
) -> None:
    async def exercise() -> None:
        start_entered, start_released = asyncio.Event(), asyncio.Event()
        finish_entered, finish_released = asyncio.Event(), asyncio.Event()
        recorder = Recorder()
        timeline = fake_probe.timeline
        request = ExecutionRequest("Read")

        async def gated_handler(event: AgentEvent) -> None:
            await recorder.handle(event)
            if isinstance(event, ExecutionStarted):
                start_entered.set()
                await start_released.wait()
                timeline.append("start callback complete")
            elif isinstance(event, ExecutionFinished):
                finish_entered.set()
                await finish_released.wait()
                timeline.append("finish callback complete")

        async def caller() -> ExecutionResult:
            result = await Harness(FakeAdapter(actions=[FakeAction("read_file")])).run(
                request, on_event=gated_handler
            )
            timeline.append("caller resumed")
            return result

        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task = group.create_task(caller())
            await start_entered.wait()
            assert recorder.events == [ExecutionStarted()]
            assert fake_probe.entries == fake_probe.sessions == []
            assert not task.done()
            start_released.set()

            await finish_entered.wait()
            assert fake_probe.entries == [request]
            assert len(fake_probe.sessions) == 1
            assert fake_probe.releases == fake_probe.sessions
            assert timeline == [
                "start callback complete",
                "adapter entered",
                "session started",
                "session closed",
                "adapter returned",
            ]
            assert not task.done()
            finish_released.set()

        assert timeline[-2:] == ["finish callback complete", "caller resumed"]
        recorder.assert_finished(task.result())

    asyncio.run(exercise())


@pytest.mark.parametrize("phase", ["start", "text", "finish"])
def test_t02_handler_failure_stops_at_the_failing_callback(
    fake_probe: FakeProbe, phase: str
) -> None:
    recorder = Recorder()
    error = RuntimeError(f"{phase} handler error")
    event_type = {
        "start": ExecutionStarted,
        "text": TextProduced,
        "finish": ExecutionFinished,
    }[phase]
    request = ExecutionRequest("Read")

    async def fail_at_event(event: AgentEvent) -> None:
        await recorder.handle(event)
        if isinstance(event, event_type):
            raise error

    with pytest.raises(RuntimeError) as caught:
        asyncio.run(
            Harness(FakeAdapter(actions=[FakeAction("read_file")])).run(
                request, on_event=fail_at_event
            )
        )

    assert caught.value is error
    assert extract_tb(caught.value.__traceback__)[-1].name == "fail_at_event"
    if phase == "start":
        assert recorder.events == [ExecutionStarted()]
        assert (
            fake_probe.entries
            == fake_probe.sessions
            == fake_probe.releases
            == fake_probe.messages
            == []
        )
    elif phase == "text":
        assert recorder.events == [
            ExecutionStarted(),
            TextProduced("text-1", "Starting the scripted actions."),
        ]
        assert fake_probe.entries == [request]
        assert len(fake_probe.sessions) == 1
        assert fake_probe.releases == fake_probe.sessions
        assert fake_probe.failures == [error]
        assert fake_probe.attempts == []
        recorder.assert_no_finish()
    else:
        assert fake_probe.entries == [request]
        (completed,) = fake_probe.returns
        assert len(fake_probe.sessions) == 1
        assert fake_probe.releases == fake_probe.sessions
        assert len(recorder.pairs()) == 1
        recorder.assert_finished(completed)


def test_t03_combined_message_waits_for_its_text_callback(
    fake_probe: FakeProbe,
) -> None:
    async def exercise() -> None:
        entered, release = asyncio.Event(), asyncio.Event()
        recorder = Recorder()

        async def hold_text(event: AgentEvent) -> None:
            await recorder.handle(event)
            if isinstance(event, TextProduced):
                entered.set()
                await release.wait()

        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task = group.create_task(
                Harness(FakeAdapter(actions=[FakeAction("read_file")])).run(
                    ExecutionRequest("Read"), on_event=hold_text
                )
            )
            await entered.wait()
            assert recorder.events == [
                ExecutionStarted(),
                TextProduced("text-1", "Starting the scripted actions."),
            ]
            assert len(fake_probe.mapped) == 2
            assert [type(event) for event in fake_probe.mapped[1]] == [
                TextProduced,
                ToolCallObserved,
            ]
            assert fake_probe.attempts == fake_probe.releases == []
            assert not task.done()
            release.set()

        assert len(recorder.pairs()) == 1
        recorder.assert_finished(task.result())
        assert_mapped_actions(fake_probe.messages, recorder, ["read_file"])

    asyncio.run(exercise())


@pytest.mark.parametrize(
    "cleanup_fault", [False, True], ids=["ordinary-cleanup", "cleanup-fault"]
)
def test_t02_t03_invalid_second_block_aborts_whole_message(
    fake_probe: FakeProbe, cleanup_fault: bool
) -> None:
    def invalid_second_block(message: FakeMessage) -> FakeMessage:
        if isinstance(message, FakeAssistantMessage):
            assert len(message.blocks) == 2
            return FakeAssistantMessage(
                (message.blocks[0], FakeToolUseBlock(" ", "read_file", None))
            )
        return message

    recorder = Recorder()
    fake_probe.transform_message = invalid_second_block
    if cleanup_fault:
        fake_probe.cleanup_error = OSError("secondary cleanup fault")

    with pytest.raises(
        ValueError, match="ToolCallObserved.tool_call_id.*nonblank"
    ) as caught:
        asyncio.run(
            Harness(FakeAdapter(actions=[FakeAction("read_file")])).run(
                ExecutionRequest("Read"), on_event=recorder.handle
            )
        )

    assert recorder.events == [ExecutionStarted()]
    assert len(fake_probe.messages) == 2
    assert fake_probe.mapped == [[]]
    assert fake_probe.attempts == []
    assert fake_probe.failures[0] is caught.value
    assert extract_tb(caught.value.__traceback__)[-1].name == "_validate_id"
    assert len(fake_probe.sessions) == 1
    assert fake_probe.releases == fake_probe.sessions
    if cleanup_fault:
        assert any(
            "OSError: secondary cleanup fault" in note
            for note in caught.value.__notes__
        )


def test_t03_handler_exception_keeps_origin_and_cleanup_note(
    fake_probe: FakeProbe,
) -> None:
    recorder = Recorder()
    primary = RuntimeError("handler fault")
    fake_probe.cleanup_error = OSError("secondary cleanup fault")

    async def fail_text(event: AgentEvent) -> None:
        await recorder.handle(event)
        if isinstance(event, TextProduced):
            raise primary

    with pytest.raises(RuntimeError) as caught:
        asyncio.run(
            Harness(FakeAdapter(actions=[FakeAction("read_file")])).run(
                ExecutionRequest("Read"), on_event=fail_text
            )
        )

    assert caught.value is primary
    assert fake_probe.failures[0] is primary
    assert extract_tb(primary.__traceback__)[-1].name == "fail_text"
    (note,) = primary.__notes__
    assert "record_close" in note and "OSError: secondary cleanup fault" in note
    assert "RuntimeError: handler fault" not in note
    recorder.assert_no_finish()
    assert len(fake_probe.sessions) == 1
    assert fake_probe.releases == fake_probe.sessions


def test_t03_cleanup_only_error_escapes_before_finish(fake_probe: FakeProbe) -> None:
    recorder = Recorder()
    error = OSError("cleanup only")
    fake_probe.cleanup_error = error

    with pytest.raises(OSError) as caught:
        asyncio.run(
            Harness(FakeAdapter(actions=[FakeAction("read_file")])).run(
                ExecutionRequest("Read"), on_event=recorder.handle
            )
        )

    assert caught.value is error
    assert len(recorder.pairs()) == 1
    recorder.assert_no_finish()
    assert len(fake_probe.sessions) == 1
    assert fake_probe.releases == fake_probe.sessions
    assert fake_probe.returns == []


@pytest.mark.parametrize(
    "cleanup_fault", [False, True], ids=["ordinary-cleanup", "cleanup-fault"]
)
def test_t03_cancellation_escapes_and_releases_once(
    fake_probe: FakeProbe, cleanup_fault: bool
) -> None:
    async def exercise() -> None:
        recorder = Recorder()
        entered, never_released = asyncio.Event(), asyncio.Event()
        cancellations: list[asyncio.CancelledError] = []
        if cleanup_fault:
            fake_probe.cleanup_error = OSError("cancellation cleanup fault")

        async def held_callback(event: AgentEvent) -> None:
            await recorder.handle(event)
            if isinstance(event, ToolCallObserved):
                entered.set()
                try:
                    await never_released.wait()
                except asyncio.CancelledError as error:
                    cancellations.append(error)
                    raise

        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task = group.create_task(
                Harness(FakeAdapter(actions=[FakeAction("read_file")] * 2)).run(
                    ExecutionRequest("Read twice"), on_event=held_callback
                )
            )
            await entered.wait()
            assert len(fake_probe.sessions) == 1
            assert fake_probe.releases == fake_probe.attempts == []
            task.cancel("caller cancelled")
            with pytest.raises(
                asyncio.CancelledError, match="caller cancelled"
            ) as caught:
                await task

        assert caught.value is cancellations[0]
        assert caught.value is fake_probe.failures[0]
        assert "held_callback" in [
            frame.name for frame in extract_tb(caught.value.__traceback__)
        ]
        if cleanup_fault:
            assert any(
                "OSError: cancellation cleanup fault" in note
                for note in caught.value.__notes__
            )
        assert [type(event) for event in recorder.events] == [
            ExecutionStarted,
            TextProduced,
            ToolCallObserved,
        ]
        assert len(fake_probe.sessions) == 1
        assert fake_probe.releases == fake_probe.sessions
        assert fake_probe.attempts == []

    asyncio.run(exercise())
