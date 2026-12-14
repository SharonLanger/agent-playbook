"""Stage 04 M2 scripted actions, execution isolation, and disconnects."""

import asyncio
from pathlib import Path
from traceback import extract_tb
from typing import cast

import pytest

from agent_playbook.execution.adapters import fake
from agent_playbook.execution.adapters.fake import FakeAction, FakeAdapter
from agent_playbook.execution.adapters.fake_mapper import (
    FakeAssistantMessage,
    FakeToolResult,
    FakeToolUseBlock,
)
from agent_playbook.execution.events import (
    AgentEvent,
    ExecutionFinished,
    ExecutionStarted,
    JsonValue,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
    to_json_value,
)
from agent_playbook.execution.harness import Harness
from agent_playbook.execution.permissions import PermissionSettings
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult, ExecutionStatus
from agent_playbook.execution.settings import ExecutionSettings
from agent_playbook.execution.system_settings import SystemSettings
from agent_playbook.execution.tool_settings import ToolRequest, ToolSettings
from tests.execution.fake_support import (
    FakeProbe,
    Recorder,
    assert_mapped_actions,
    run_fake,
)


@pytest.mark.parametrize("delay", [None, 0.0], ids=["default", "zero"])
def test_m3_t05_fake_skips_sleep_with_zero_delay(
    monkeypatch: pytest.MonkeyPatch, delay: float | None
) -> None:
    async def unexpected_sleep(seconds: float) -> None:
        pytest.fail(f"Zero delay unexpectedly requested sleep({seconds})")

    monkeypatch.setattr(fake, "sleep", unexpected_sleep)
    actions = (FakeAction("read_file"),)
    adapter = (
        FakeAdapter(actions=actions)
        if delay is None
        else FakeAdapter(actions=actions, delay_seconds=delay)
    )

    recorder, result = run_fake(adapter, ExecutionRequest("Read"))

    assert result.status is ExecutionStatus.COMPLETED
    ((_, observed),) = recorder.pairs()
    assert observed.status is ToolStatus.SUCCEEDED


@pytest.mark.parametrize("denied", [False, True], ids=["allowed", "blocked"])
def test_m3_t06_fractional_delay_is_awaited_before_the_action_result(
    monkeypatch: pytest.MonkeyPatch, denied: bool
) -> None:
    timeline: list[AgentEvent | float] = []

    async def record_sleep(seconds: float) -> None:
        timeline.append(seconds)

    async def observe(event: AgentEvent) -> None:
        timeline.append(event)

    monkeypatch.setattr(fake, "sleep", record_sleep)
    adapter = FakeAdapter(actions=(FakeAction("read_file"),), delay_seconds=0.25)
    reason = "read_file is explicitly denied at 'docs/example.md'"
    permissions = PermissionSettings(
        disallowed=(ToolRequest("read_file", ("docs/example.md",)),) if denied else ()
    )
    request = ExecutionRequest("Read", ExecutionSettings(permissions=permissions))

    result = asyncio.run(Harness(adapter).run(request, on_event=observe))

    expected_status = ExecutionStatus.FAILED if denied else ExecutionStatus.COMPLETED
    assert result == ExecutionResult(expected_status, error=reason if denied else None)
    assert timeline == [
        ExecutionStarted(),
        TextProduced("text-1", "Starting the scripted actions."),
        ToolCallObserved("call-1", "read_file", {"path": "docs/example.md"}),
        0.25,
        ToolResultObserved(
            "call-1",
            reason if denied else "read_file completed",
            ToolStatus.FAILED if denied else ToolStatus.SUCCEEDED,
        ),
        ExecutionFinished(result),
    ]


@pytest.mark.parametrize(
    ("delay", "error"),
    [
        pytest.param(-0.5, ValueError, id="negative"),
        pytest.param(float("nan"), ValueError, id="nan"),
        pytest.param(float("inf"), ValueError, id="positive-infinity"),
        pytest.param(float("-inf"), ValueError, id="negative-infinity"),
        pytest.param(10**400, ValueError, id="out-of-float-range"),
        pytest.param(True, TypeError, id="boolean"),
        pytest.param("0.25", TypeError, id="nonnumeric"),
    ],
)
def test_m3_t06_invalid_delay_is_rejected_during_construction(
    delay: object, error: type[Exception]
) -> None:
    with pytest.raises(error, match="delay_seconds"):
        FakeAdapter(
            actions=(FakeAction("read_file"),), delay_seconds=cast(float, delay)
        )


def test_m3_t06_cancel_during_sleep_propagates_and_closes_session(
    monkeypatch: pytest.MonkeyPatch, fake_probe: FakeProbe
) -> None:
    async def exercise() -> None:
        waiting, release = asyncio.Event(), asyncio.Event()
        recorder = Recorder()

        async def hold_sleep(seconds: float) -> None:
            assert seconds == 0.25
            waiting.set()
            await release.wait()

        monkeypatch.setattr(fake, "sleep", hold_sleep)
        adapter = FakeAdapter(actions=(FakeAction("read_file"),), delay_seconds=0.25)
        harness = Harness(adapter)

        async with asyncio.TaskGroup() as group:
            run = group.create_task(
                harness.run(ExecutionRequest("Read"), on_event=recorder.handle)
            )
            at_sleep = group.create_task(waiting.wait())
            await asyncio.wait((run, at_sleep), return_when=asyncio.FIRST_COMPLETED)

            assert waiting.is_set() and not run.done()
            prefix = [
                ExecutionStarted(),
                TextProduced("text-1", "Starting the scripted actions."),
                ToolCallObserved("call-1", "read_file", {"path": "docs/example.md"}),
            ]
            assert recorder.events == prefix
            assert len(fake_probe.sessions) == 1 and fake_probe.releases == []

            run.cancel("cancelled during fake delay")
            with pytest.raises(
                asyncio.CancelledError, match="cancelled during fake delay"
            ) as caught:
                await run

        assert run.cancelled()
        assert fake_probe.failures == [caught.value]
        assert fake_probe.returns == []
        assert fake_probe.releases == fake_probe.sessions
        assert recorder.events == prefix

    asyncio.run(exercise())


def test_t02_disconnect_waits_for_second_result_then_releases(
    fake_probe: FakeProbe,
) -> None:
    async def exercise() -> None:
        request = ExecutionRequest("Five reads")
        actions = [FakeAction("read_file")] * 5
        recorder = Recorder()
        held, release = asyncio.Event(), asyncio.Event()

        async def hold_second_result(event: AgentEvent) -> None:
            await recorder.handle(event)
            if isinstance(event, ToolResultObserved) and event.tool_call_id == "call-2":
                held.set()
                await release.wait()

        async def call() -> ConnectionError:
            with pytest.raises(ConnectionError, match="after 2 actions") as caught:
                await Harness(FakeAdapter(actions=actions, disconnect_after=2)).run(
                    request, on_event=hold_second_result
                )
            assert len(fake_probe.sessions) == 1
            assert fake_probe.releases == fake_probe.sessions
            return caught.value

        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task = group.create_task(call())
            await held.wait()
            assert not task.done()
            assert fake_probe.releases == []
            assert_mapped_actions(fake_probe.messages, recorder, ["read_file"] * 2)
            recorder.assert_no_finish()
            release.set()

        assert task.result() is fake_probe.failures[0]
        assert extract_tb(task.result().__traceback__)[-1].name == "_run_actions"
        assert len(fake_probe.attempts) == len(recorder.pairs()) == 2
        assert_mapped_actions(fake_probe.messages, recorder, ["read_file"] * 2)
        recorder.assert_no_finish()
        assert fake_probe.returns == []

        control = Recorder()
        control_result = await Harness(FakeAdapter(actions=actions)).run(
            request, on_event=control.handle
        )
        control.assert_finished(control_result)
        assert_mapped_actions(fake_probe.messages[5:], control, ["read_file"] * 5)
        assert control_result.status is ExecutionStatus.COMPLETED
        assert len(fake_probe.sessions) == 2
        assert fake_probe.releases == fake_probe.sessions

    asyncio.run(exercise())


@pytest.mark.parametrize("mode", ["last-result", "handler-wins", "denied-disconnects"])
def test_t02_disconnect_at_last_planned_action(
    fake_probe: FakeProbe, mode: str
) -> None:
    recorder = Recorder()
    handler_error = RuntimeError("Result handler failed before disconnect")
    request = (
        ExecutionRequest("Read", ExecutionSettings(tools=ToolSettings(())))
        if mode == "denied-disconnects"
        else ExecutionRequest("Read")
    )
    explicit = ExecutionResult(
        ExecutionStatus.COMPLETED, final_text="Normal scenario outcome"
    )

    async def handler(event: AgentEvent) -> None:
        await recorder.handle(event)
        if isinstance(event, ToolResultObserved) and mode == "handler-wins":
            raise handler_error

    adapter = FakeAdapter(
        actions=(FakeAction("read_file"),), result=explicit, disconnect_after=1
    )
    expected_error = RuntimeError if mode == "handler-wins" else ConnectionError
    with pytest.raises(expected_error) as caught:
        asyncio.run(Harness(adapter).run(request, on_event=handler))

    assert caught.value is fake_probe.failures[0]
    if mode == "handler-wins":
        assert caught.value is handler_error
    else:
        assert "after 1 actions" in str(caught.value)
    ((_, result),) = recorder.pairs()
    assert result.status is (
        ToolStatus.FAILED if mode == "denied-disconnects" else ToolStatus.SUCCEEDED
    )
    assert len(fake_probe.sessions) == 1
    assert fake_probe.releases == fake_probe.sessions
    recorder.assert_no_finish()
    assert fake_probe.returns == []


def test_t05_overlap_during_delivery_then_reuse(fake_probe: FakeProbe) -> None:
    async def exercise() -> None:
        paths = ["docs/public/first.md", "docs/public/second.md"]
        actions = [
            FakeAction("read_file", input={"path": path}, output=path) for path in paths
        ]
        harness = Harness(FakeAdapter(actions=actions))
        scope_a, scope_b = (
            ToolRequest("read_file", ("docs/",)),
            ToolRequest("read_file", ("docs/public/",)),
        )
        request_a = ExecutionRequest(
            "Summarize the design",
            ExecutionSettings(
                tools=ToolSettings((scope_a,)), system=SystemSettings("/repo")
            ),
        )
        request_b = ExecutionRequest(
            "Summarize the release",
            ExecutionSettings(
                tools=ToolSettings((scope_b,)), system=SystemSettings("/repo")
            ),
        )
        held, release = asyncio.Event(), asyncio.Event()
        first, second = Recorder(), Recorder()

        async def hold_first_call(event: AgentEvent) -> None:
            await first.handle(event)
            if isinstance(event, ToolCallObserved) and event.tool_call_id == "call-1":
                held.set()
                await release.wait()

        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task_a = group.create_task(harness.run(request_a, on_event=hold_first_call))
            await held.wait()
            a_prefix = list(first.events)
            assert [type(event) for event in a_prefix] == [
                ExecutionStarted,
                TextProduced,
                ToolCallObserved,
            ]
            result_b = await harness.run(request_b, on_event=second.handle)
            second.assert_finished(result_b)
            assert len(second.pairs()) == 2
            assert first.events == a_prefix and not task_a.done()
            release.set()

        result_a = task_a.result()
        first.assert_finished(result_a)
        assert result_a is not result_b
        for recorder in (first, second):
            pairs = recorder.pairs()
            assert [call.input for call, _ in pairs] == [
                {"path": path} for path in paths
            ]
            assert [result.output for _, result in pairs] == paths
            assert [result.status for _, result in pairs] == [ToolStatus.SUCCEEDED] * 2
        assert len(fake_probe.declarations) == 2
        assert (
            fake_probe.declarations[0] is scope_a
            and fake_probe.declarations[1] is scope_b
        )
        expected = [
            (request_a.task, (Path("/repo/docs"),)),
            (request_b.task, (Path("/repo/docs/public"),)),
        ]
        for session, (task, paths) in zip(fake_probe.sessions, expected, strict=True):
            assert session.options.task == task
            assert [
                (rule.tool_id, rule.paths) for rule in session.options.available
            ] == [("read_file", paths)]
            assert session.options.auto_approved == session.options.disallowed == ()
        assert fake_probe.releases == list(reversed(fake_probe.sessions))

        transcripts = (list(first.events), list(second.events))
        third, fresh = Recorder(), Recorder()
        third_result = await harness.run(request_a, on_event=third.handle)
        fresh_result = await Harness(FakeAdapter(actions=actions)).run(
            request_a, on_event=fresh.handle
        )
        third.assert_finished(third_result)
        fresh.assert_finished(fresh_result)
        assert third.events == fresh.events == transcripts[0]
        assert (
            third_result == fresh_result == ExecutionResult(ExecutionStatus.COMPLETED)
        )
        assert (first.events, second.events) == transcripts

    asyncio.run(exercise())


def test_t05_overlap_after_preparation_and_before_startup(
    fake_probe: FakeProbe,
) -> None:
    async def exercise() -> None:
        scope_a = ToolRequest("read_file", ("docs", "shared"))
        scope_b = ToolRequest("read_file", ("src", "shared"))
        request_a = ExecutionRequest(
            "First task",
            ExecutionSettings(
                tools=ToolSettings((scope_a,)), system=SystemSettings("/repo")
            ),
        )
        request_b = ExecutionRequest(
            "Second task",
            ExecutionSettings(
                tools=ToolSettings((scope_b,)), system=SystemSettings("/repo")
            ),
        )
        harness = Harness(
            FakeAdapter(
                actions=[FakeAction("read_file", input={"path": "shared/entry.md"})]
            )
        )
        first, second = Recorder(), Recorder()
        held, release = asyncio.Event(), asyncio.Event()

        async def pause_prepared_options(_options: object) -> None:
            assert (
                fake_probe.sessions == fake_probe.attempts == fake_probe.messages == []
            )
            if not held.is_set():
                assert fake_probe.declarations == [scope_a]
                held.set()
                await release.wait()
            else:
                assert fake_probe.declarations == [scope_a, scope_b]

        fake_probe.before_start = pause_prepared_options
        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task_a = group.create_task(harness.run(request_a, on_event=first.handle))
            await held.wait()
            result_b = await harness.run(request_b, on_event=second.handle)
            assert first.events == [ExecutionStarted()]
            assert not task_a.done()
            release.set()

        assert len(fake_probe.declarations) == 2
        assert (
            fake_probe.declarations[0] is scope_a
            and fake_probe.declarations[1] is scope_b
        )
        expected = [
            (request_b.task, (Path("/repo/src"), Path("/repo/shared"))),
            (request_a.task, (Path("/repo/docs"), Path("/repo/shared"))),
        ]
        for session, (task, paths) in zip(fake_probe.sessions, expected, strict=True):
            assert session.options.task == task
            assert [
                (rule.tool_id, rule.paths) for rule in session.options.available
            ] == [("read_file", paths)]
            assert session.options.auto_approved == session.options.disallowed == ()
        assert [session for session, _ in fake_probe.attempts] == fake_probe.sessions
        assert fake_probe.releases == fake_probe.sessions
        for recorder, result in ((first, task_a.result()), (second, result_b)):
            recorder.assert_finished(result)
            ((call, observation),) = recorder.pairs()
            assert (
                call.input == {"path": "shared/entry.md"}
                and observation.status is ToolStatus.SUCCEEDED
            )

    asyncio.run(exercise())


def test_t05_overlap_keeps_explicit_directory_evidence_local(
    fake_probe: FakeProbe,
) -> None:
    async def exercise() -> None:
        request_a = ExecutionRequest(
            "Directory scope",
            ExecutionSettings(
                tools=ToolSettings((ToolRequest("read_file", ("docs/",)),)),
                system=SystemSettings("/repo"),
            ),
        )
        request_b = ExecutionRequest(
            "Extensionless file scope",
            ExecutionSettings(
                tools=ToolSettings((ToolRequest("read_file", ("docs",)),)),
                system=SystemSettings("/repo"),
            ),
        )
        harness = Harness(
            FakeAdapter(actions=[FakeAction("read_file", input={"path": "docs"})])
        )
        first, second = Recorder(), Recorder()
        held, release = asyncio.Event(), asyncio.Event()

        async def hold_first_call(event: AgentEvent) -> None:
            await first.handle(event)
            if isinstance(event, ToolCallObserved):
                held.set()
                await release.wait()

        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task_a = group.create_task(harness.run(request_a, on_event=hold_first_call))
            await held.wait()
            a_prefix = list(first.events)
            assert [type(event) for event in a_prefix] == [
                ExecutionStarted,
                TextProduced,
                ToolCallObserved,
            ]
            result_b = await harness.run(request_b, on_event=second.handle)
            second.assert_finished(result_b)
            assert result_b.status is ExecutionStatus.COMPLETED
            assert first.events == a_prefix and not task_a.done()
            release.set()

        result_a = task_a.result()
        first.assert_finished(result_a)
        assert result_a.status is ExecutionStatus.FAILED
        assert result_a.error is not None and "got a directory" in result_a.error
        for recorder, status in (
            (first, ToolStatus.FAILED),
            (second, ToolStatus.SUCCEEDED),
        ):
            ((call, observation),) = recorder.pairs()
            assert call.input == {"path": "docs"}
            assert observation.status is status
        assert [session.options.task for session in fake_probe.sessions] == [
            request_a.task,
            request_b.task,
        ]
        assert [
            [(rule.paths, rule.directory_paths) for rule in session.options.available]
            for session in fake_probe.sessions
        ] == [
            [((Path("/repo/docs"),), (Path("/repo/docs"),))],
            [((Path("/repo/docs"),), ())],
        ]
        assert fake_probe.releases == list(reversed(fake_probe.sessions))

    asyncio.run(exercise())


def test_t05_overlapping_disconnects_count_pairs_independently(
    fake_probe: FakeProbe,
) -> None:
    async def exercise() -> None:
        harness = Harness(
            FakeAdapter(actions=[FakeAction("read_file")] * 5, disconnect_after=2)
        )
        request_a, request_b = ExecutionRequest("A"), ExecutionRequest("B")
        first, second = Recorder(), Recorder()
        held, release = asyncio.Event(), asyncio.Event()

        async def hold_second_call(event: AgentEvent) -> None:
            await first.handle(event)
            if isinstance(event, ToolCallObserved) and event.tool_call_id == "call-2":
                held.set()
                await release.wait()

        async def disconnect(
            request: ExecutionRequest, callback: Recorder | None
        ) -> ConnectionError:
            handler = callback.handle if callback is not None else hold_second_call
            with pytest.raises(ConnectionError, match="after 2 actions") as caught:
                await harness.run(request, on_event=handler)
            assert [session.options.task for session in fake_probe.releases].count(
                request.task
            ) == 1
            return caught.value

        async with asyncio.timeout(5), asyncio.TaskGroup() as group:
            task_a = group.create_task(disconnect(request_a, None))
            await held.wait()
            prefix = list(first.events)
            assert [type(event) for event in prefix] == [
                ExecutionStarted,
                TextProduced,
                ToolCallObserved,
                ToolResultObserved,
                ToolCallObserved,
            ]
            assert len(fake_probe.attempts) == 1
            error_b = await disconnect(request_b, second)
            assert len(second.pairs()) == 2
            second.assert_no_finish()
            assert first.events == prefix and not task_a.done()
            assert [session.options.task for session in fake_probe.releases] == ["B"]
            release.set()

        for recorder in (first, second):
            pairs = recorder.pairs()
            assert [(call.tool_name, result.status) for call, result in pairs] == [
                ("read_file", ToolStatus.SUCCEEDED)
            ] * 2
            recorder.assert_no_finish()
        assert (
            fake_probe.failures[0] is error_b
            and fake_probe.failures[1] is task_a.result()
        )
        assert error_b is not task_a.result()
        assert [session.options.task for session in fake_probe.sessions] == ["A", "B"]
        assert fake_probe.releases == list(reversed(fake_probe.sessions))
        assert fake_probe.returns == []

    asyncio.run(exercise())


def test_t06_actions_must_be_supplied() -> None:
    with pytest.raises(TypeError, match="actions"):
        FakeAdapter()  # pyright: ignore[reportCallIssue]


@pytest.mark.parametrize(
    ("bad_setting", "error", "field"),
    [
        pytest.param(
            {"actions": [object()]}, TypeError, "actions", id="wrong-action-element"
        ),
        pytest.param(
            {"actions": iter(())}, TypeError, "actions", id="wrong-sequence-type"
        ),
        pytest.param({"result": "completed"}, TypeError, "result", id="wrong-result"),
        pytest.param(
            {"disconnect_after": True},
            TypeError,
            "disconnect_after",
            id="bool-disconnect",
        ),
        pytest.param(
            {"disconnect_after": 1.0},
            TypeError,
            "disconnect_after",
            id="float-disconnect",
        ),
        pytest.param(
            {"disconnect_after": 0},
            ValueError,
            "disconnect_after",
            id="zero-disconnect",
        ),
        pytest.param(
            {"disconnect_after": -1},
            ValueError,
            "disconnect_after",
            id="negative-disconnect",
        ),
        pytest.param(
            {"disconnect_after": 2},
            ValueError,
            "disconnect_after",
            id="late-disconnect",
        ),
        pytest.param(
            {"actions": (), "disconnect_after": 1},
            ValueError,
            "disconnect_after",
            id="empty-disconnect",
        ),
    ],
)
def test_t06_invalid_setup_is_rejected_immediately(
    bad_setting: dict[str, object], error: type[Exception], field: str
) -> None:
    settings: dict[str, object] = {"actions": [FakeAction("read_file")]}
    settings.update(bad_setting)
    with pytest.raises(error, match=field):
        FakeAdapter(**settings)  # pyright: ignore[reportArgumentType]


def test_t06_explicit_empty_script_prepares_and_returns_direct_answer(
    fake_probe: FakeProbe,
) -> None:
    request = ExecutionRequest(
        "Answer from supplied text",
        ExecutionSettings(tools=ToolSettings((ToolRequest("read_file"),))),
    )
    final = ExecutionResult(ExecutionStatus.COMPLETED, final_text="No read needed")
    recorder, result = run_fake(FakeAdapter(actions=(), result=final), request)
    assert recorder.events == [ExecutionStarted(), ExecutionFinished(final)]
    assert result is final
    assert fake_probe.declarations == list(request.settings.tools.available or ())
    assert (
        len(fake_probe.sessions) == 1
        and len(fake_probe.sessions[0].options.available) == 1
    )
    assert fake_probe.mapped == [[]] and fake_probe.attempts == []


@pytest.mark.parametrize("count", [2, 5])
def test_t06_action_count_and_repeatability_through_mapper(
    fake_probe: FakeProbe, count: int
) -> None:
    request = ExecutionRequest("Run a configured number of reads")
    actions = [FakeAction("read_file")] * count
    first, first_result = run_fake(FakeAdapter(actions=actions), request)
    boundary = len(fake_probe.messages)
    second, second_result = run_fake(FakeAdapter(actions=tuple(actions)), request)

    for messages, recorder in (
        (fake_probe.messages[:boundary], first),
        (fake_probe.messages[boundary:], second),
    ):
        assert_mapped_actions(messages, recorder, ["read_file"] * count)
        assert len(messages) == 1 + 2 * count
        pairs = recorder.pairs()
        assert [call.input for call, _ in pairs] == [
            {"path": "docs/example.md"}
        ] * count
        assert [result.output for _, result in pairs] == ["read_file completed"] * count
    assert fake_probe.messages[:boundary] == fake_probe.messages[boundary:]
    assert first.events == second.events
    assert first_result == second_result == ExecutionResult(ExecutionStatus.COMPLETED)


@pytest.mark.parametrize("pattern", ["read-only", "grouped", "alternating"])
def test_t07_actions_choose_tool_order_independent_of_available_tools(
    fake_probe: FakeProbe, pattern: str
) -> None:
    read, edit = (
        ToolRequest("read_file", ("docs",)),
        ToolRequest("edit_file", ("docs",)),
    )
    expanded_request = ExecutionRequest(
        "Review documentation",
        ExecutionSettings(
            tools=ToolSettings((read, edit)),
            permissions=PermissionSettings(auto_approved=(edit,)),
        ),
    )
    names = {
        "read-only": ["read_file"] * 5,
        "grouped": ["read_file"] * 5 + ["edit_file"] * 5,
        "alternating": ["read_file", "edit_file"] * 5,
    }[pattern]
    adapter = FakeAdapter(actions=[FakeAction(name) for name in names])
    basic = None
    if pattern == "read-only":
        basic_request = ExecutionRequest(
            expanded_request.task, ExecutionSettings(tools=ToolSettings((read,)))
        )
        basic, _ = run_fake(adapter, basic_request)
        assert_mapped_actions(fake_probe.messages, basic, names)

    boundary = len(fake_probe.messages)
    recorder, _ = run_fake(adapter, expanded_request)
    assert_mapped_actions(fake_probe.messages[boundary:], recorder, names)
    if basic is not None:
        assert recorder.events == basic.events
        assert [len(session.options.available) for session in fake_probe.sessions] == [
            1,
            2,
        ]


@pytest.mark.parametrize("override", ["both", "input-only", "output-only"])
def test_t09_third_action_payload_overrides_do_not_affect_siblings(
    fake_probe: FakeProbe, override: str
) -> None:
    request = ExecutionRequest(
        "Read docs",
        ExecutionSettings(tools=ToolSettings((ToolRequest("read_file", ("docs",)),))),
    )
    reads = [FakeAction("read_file")] * 5
    original, _ = run_fake(FakeAdapter(actions=reads), request)
    boundary = len(fake_probe.messages)
    path = {"path": "docs/design.md"}
    text = "Third read: design draft"
    actions = list(reads)
    if override == "both":
        actions[2] = FakeAction(
            "read_file", input={"path": "docs/design.md"}, output=text
        )
    elif override == "input-only":
        actions[2] = FakeAction("read_file", input={"path": "docs/design.md"})
    else:
        actions[2] = FakeAction("read_file", output=text)
    changed, _ = run_fake(FakeAdapter(actions=actions), request)
    assert_mapped_actions(fake_probe.messages[boundary:], changed, ["read_file"] * 5)
    old_pairs, new_pairs = original.pairs(), changed.pairs()
    assert old_pairs[:2] + old_pairs[3:] == new_pairs[:2] + new_pairs[3:]
    assert old_pairs[2][0].input == {"path": "docs/example.md"}
    assert old_pairs[2][1].output == "read_file completed"
    call, result = new_pairs[2]
    assert call.tool_call_id == result.tool_call_id == "call-3"
    assert call.input == (old_pairs[2][0].input if override == "output-only" else path)
    assert result.output == (
        old_pairs[2][1].output if override == "input-only" else text
    )


def test_t09_snapshots_actions_and_nested_payloads_at_their_ownership_boundaries(
    fake_probe: FakeProbe,
) -> None:
    details: list[JsonValue] = ["original input"]
    returned: list[JsonValue] = ["original output", None]
    supplied_input: dict[str, JsonValue] = {
        "path": "docs/first.md",
        "nested": {"detail": details},
    }
    supplied_output: dict[str, JsonValue] = {"nested": [returned]}
    custom = FakeAction("read_file", input=supplied_input, output=supplied_output)
    supplied_input["path"] = "elsewhere.md"
    details[0] = "changed input"
    returned.append("extra output")
    supplied_output["added"] = True
    actions = [custom, FakeAction("read_file", output=None), FakeAction("read_file")]
    adapter = FakeAdapter(actions=actions)
    actions[:] = [FakeAction("write_file")]
    request = ExecutionRequest("Use the original script")

    first, _ = run_fake(adapter, request)
    boundary = len(fake_probe.messages)
    second, _ = run_fake(adapter, request)
    for messages, recorder in (
        (fake_probe.messages[:boundary], first),
        (fake_probe.messages[boundary:], second),
    ):
        assert_mapped_actions(messages, recorder, ["read_file"] * 3)
        (call, result), (_, null_result), (_, default_result) = recorder.pairs()
        assert to_json_value(call.input) == {
            "path": "docs/first.md",
            "nested": {"detail": ["original input"]},
        }
        assert to_json_value(result.output) == {"nested": [["original output", None]]}
        assert null_result.output is None
        assert default_result.output == "read_file completed"

    first_call, second_call = fake_probe.messages[1], fake_probe.messages[boundary + 1]
    first_result, second_result = (
        fake_probe.messages[2],
        fake_probe.messages[boundary + 2],
    )
    assert isinstance(first_call, FakeAssistantMessage) and isinstance(
        second_call, FakeAssistantMessage
    )
    use, next_use = first_call.blocks[-1], second_call.blocks[-1]
    assert isinstance(use, FakeToolUseBlock) and isinstance(next_use, FakeToolUseBlock)
    assert use.input is not next_use.input
    assert isinstance(first_result, FakeToolResult) and isinstance(
        second_result, FakeToolResult
    )
    assert first_result.output is not second_result.output


@pytest.mark.parametrize("field", ["input", "output"])
def test_t09_deep_acyclic_action_payload_survives_full_path(field: str) -> None:
    deep: JsonValue = "deep leaf"
    for _ in range(4000):
        deep = [deep]
    action = (
        FakeAction("read_file", input={"path": "docs/example.md", "deep": deep})
        if field == "input"
        else FakeAction("read_file", output=deep)
    )
    recorder, _ = run_fake(FakeAdapter(actions=[action]), ExecutionRequest("Read"))

    ((call, observation),) = recorder.pairs()
    assert observation.status is ToolStatus.SUCCEEDED
    if field == "input":
        assert call.input is not None and call.input["path"] == "docs/example.md"
        exported = to_json_value(call.input["deep"])
    else:
        exported = to_json_value(observation.output)
    for _ in range(4000):
        assert isinstance(exported, list) and len(exported) == 1
        exported = exported[0]
    assert exported == "deep leaf"


@pytest.mark.parametrize("field", ["input", "output"])
def test_t09_cyclic_override_is_rejected_at_action_construction(field: str) -> None:
    cycle: list[JsonValue] = []
    cycle.append(cycle)
    with pytest.raises(ValueError, match=rf"FakeAction\.{field}.*cycle"):
        if field == "input":
            FakeAction("read_file", input={"path": "docs/example.md", "cycle": cycle})
        else:
            FakeAction("read_file", output=cycle)


@pytest.mark.parametrize(
    ("tool_name", "error"),
    [(" \t", ValueError), (42, TypeError)],
    ids=["blank", "non-string"],
)
def test_t09_action_validates_tool_name_at_construction(
    tool_name: object, error: type[Exception]
) -> None:
    with pytest.raises(error, match="FakeAction.tool_name"):
        FakeAction(cast(str, tool_name))


def test_t09_action_rejects_non_object_input() -> None:
    with pytest.raises(TypeError, match="FakeAction.input.*JSON object"):
        FakeAction("read_file", input=cast("dict[str, JsonValue]", ["not an object"]))


@pytest.mark.parametrize("field", ["input", "output"])
@pytest.mark.parametrize(
    ("invalid", "error", "diagnostic"),
    [(object(), TypeError, "JSON value"), (float("inf"), ValueError, "finite")],
    ids=["unsupported-nested-value", "non-finite-number"],
)
def test_t09_action_validates_both_nested_json_overrides(
    field: str, invalid: object, error: type[Exception], diagnostic: str
) -> None:
    payload: dict[str, JsonValue] = {
        "path": "docs/example.md",
        "nested": [cast(JsonValue, invalid)],
    }
    with pytest.raises(error, match=rf"FakeAction\.{field}.*nested.*{diagnostic}"):
        if field == "input":
            FakeAction("read_file", input=payload)
        else:
            FakeAction("read_file", output=payload)
