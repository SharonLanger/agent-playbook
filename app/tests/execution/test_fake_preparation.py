"""M2-T04 and the pinned M1 settings and capability follow-through."""

import asyncio
import builtins
import io
import os
from collections.abc import Callable
from itertools import product
from pathlib import Path
from typing import cast

import pytest

from agent_playbook.agents.agent import Agent
from agent_playbook.execution.adapters import fake
from agent_playbook.execution.adapters.fake import FakeAction, FakeAdapter
from agent_playbook.execution.contracts.execution_adapter import ToolResolutionError
from agent_playbook.execution.events import (
    AgentEvent,
    ExecutionStarted,
    JsonValue,
    ToolStatus,
)
from agent_playbook.execution.harness import Harness
from agent_playbook.execution.model_settings import (
    ModelEffort,
    ModelSettings,
    ModelTier,
)
from agent_playbook.execution.permissions import PermissionSettings
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult, ExecutionStatus
from agent_playbook.execution.settings import ExecutionSettings
from agent_playbook.execution.system_settings import SystemSettings
from agent_playbook.execution.tool_settings import ToolRequest, ToolSettings
from tests.execution.fake_support import FakeProbe, Recorder, run_fake


def file_request(
    *,
    available: tuple[ToolRequest, ...] | None = None,
    approved: tuple[ToolRequest, ...] = (),
    denied: tuple[ToolRequest, ...] = (),
    directory: str | None = "/repo",
) -> ExecutionRequest:
    return ExecutionRequest(
        "Simulate file tools",
        ExecutionSettings(
            tools=ToolSettings(available),
            permissions=PermissionSettings(approved, denied),
            system=SystemSettings(directory),
        ),
    )


@pytest.mark.parametrize(
    ("declared", "expected", "status"),
    [
        pytest.param(
            None,
            ("read_file", "edit_file", "write_file"),
            ToolStatus.SUCCEEDED,
            id="default",
        ),
        pytest.param((), (), ToolStatus.FAILED, id="empty-even-with-approval"),
        pytest.param(
            (ToolRequest("read_file"),),
            ("read_file",),
            ToolStatus.SUCCEEDED,
            id="read-only",
        ),
    ],
)
def test_t04_actual_available_options_and_default_read(
    fake_probe: FakeProbe,
    declared: tuple[ToolRequest, ...] | None,
    expected: tuple[str, ...],
    status: ToolStatus,
) -> None:
    approved = (ToolRequest("read_file"),) if declared == () else ()
    request = file_request(available=declared, approved=approved)
    recorder, result = run_fake(
        FakeAdapter(actions=(FakeAction("read_file"),)), request
    )

    options = fake_probe.sessions[0].options
    assert tuple(rule.tool_id for rule in options.available) == expected
    assert all(rule.paths == (Path("/repo"),) for rule in options.available)
    assert tuple(rule.tool_id for rule in options.auto_approved) == tuple(
        entry.tool_id for entry in approved
    )
    assert options.disallowed == ()
    assert recorder.pairs()[0][1].status is status
    if declared == ():
        assert result.status is ExecutionStatus.FAILED
        assert result.error is not None and "unavailable" in result.error
    else:
        assert result.status is ExecutionStatus.COMPLETED
    assert request.settings.tools.available is declared


_OMITTED = tuple(ToolRequest(tool) for tool in ("read_file", "edit_file", "write_file"))
_EXPLICIT_NONE = tuple(
    ToolRequest(tool, None) for tool in ("read_file", "edit_file", "write_file")
)
_EMPTY_SCOPES = tuple(
    ToolRequest(tool, ()) for tool in ("read_file", "edit_file", "write_file")
)


@pytest.mark.parametrize(
    "declarations",
    [_OMITTED, _EXPLICIT_NONE, _EMPTY_SCOPES],
    ids=["omitted", "none", "empty"],
)
@pytest.mark.parametrize(
    "use_process_directory",
    [False, True],
    ids=["explicit-directory", "invocation-directory"],
)
def test_t04_root_defaults_for_each_file_tool_and_permission_group(
    fake_probe: FakeProbe,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    declarations: tuple[ToolRequest, ...],
    use_process_directory: bool,
) -> None:
    tmp_path = tmp_path.resolve()
    origin = tmp_path / "process"
    origin.mkdir()
    monkeypatch.chdir(origin)
    configured = tmp_path / "explicit"
    expected = origin if use_process_directory else configured
    request = file_request(
        available=declarations,
        approved=declarations,
        denied=declarations,
        directory=None if use_process_directory else str(configured),
    )

    def move_process_during_first_resolution(_declaration: ToolRequest) -> None:
        if len(fake_probe.declarations) == 1:
            assert fake_probe.attempts == fake_probe.sessions == []
            monkeypatch.chdir(tmp_path)

    fake_probe.before_resolve = move_process_during_first_resolution
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction(tool.tool_id) for tool in declarations]),
        request,
    )

    options = fake_probe.sessions[0].options
    assert Path.cwd() == tmp_path
    assert options.working_directory == expected
    for group in (options.available, options.auto_approved, options.disallowed):
        assert [(rule.tool_id, rule.paths) for rule in group] == [
            (tool.tool_id, (expected,)) for tool in declarations
        ]
    assert len(fake_probe.declarations) == 9
    for observed, submitted in zip(
        fake_probe.declarations, declarations * 3, strict=True
    ):
        assert observed is submitted
    assert all(
        tool_result.status is ToolStatus.FAILED for _, tool_result in recorder.pairs()
    )
    assert len(recorder.pairs()) == 3
    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None and "explicitly denied" in result.error
    assert request.settings.tools.available is declarations
    assert request.settings.permissions.auto_approved is declarations
    assert request.settings.permissions.disallowed is declarations


@pytest.mark.parametrize("tool_id", ["edit_file", "write_file"])
@pytest.mark.parametrize(
    ("approved", "denied", "expected"),
    [
        (False, False, ToolStatus.FAILED),
        (True, False, ToolStatus.SUCCEEDED),
        (True, True, ToolStatus.FAILED),
    ],
    ids=["no-preapproval", "matching-preapproval", "matching-denial-wins"],
)
def test_t04_mutations_need_preapproval_and_denial_wins(
    fake_probe: FakeProbe,
    tool_id: str,
    approved: bool,
    denied: bool,
    expected: ToolStatus,
) -> None:
    available = ToolRequest(tool_id, ("src",))
    approval = ToolRequest(tool_id, ("src/generated",))
    denial = ToolRequest(tool_id, ("src/generated/nested",))
    path = "src/generated/nested/script.py"
    request = file_request(
        available=(available,),
        approved=(approval,) if approved else (),
        denied=(denial,) if denied else (),
    )
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction(tool_id, input={"path": path})]), request
    )

    options = fake_probe.sessions[0].options
    assert [rule.paths for rule in options.available] == [(Path("/repo/src"),)]
    assert [rule.paths for rule in options.auto_approved] == (
        [(Path("/repo/src/generated"),)] if approved else []
    )
    assert [rule.paths for rule in options.disallowed] == (
        [(Path("/repo/src/generated/nested"),)] if denied else []
    )
    (pair,) = recorder.pairs()
    assert pair[0].input == {"path": path}
    assert pair[1].status is expected
    if expected is ToolStatus.FAILED:
        assert result.status is ExecutionStatus.FAILED
        assert (
            result.error is not None
            and ("explicitly denied" if denied else "requires approval") in result.error
        )
    else:
        assert result.status is ExecutionStatus.COMPLETED


def test_t04_denied_attempt_does_not_stop_a_permitted_alternative(
    fake_probe: FakeProbe,
) -> None:
    request = file_request(
        available=(ToolRequest("edit_file", ("src",)),),
        approved=(ToolRequest("edit_file", ("src",)),),
        denied=(ToolRequest("edit_file", ("src/generated",)),),
    )
    final = ExecutionResult(
        ExecutionStatus.COMPLETED, final_text="Used the source alternative"
    )
    actions = [
        FakeAction("edit_file", input={"path": "src/generated/nested/app.py"}),
        FakeAction("edit_file", input={"path": "src/app.py"}),
    ]
    recorder, result = run_fake(FakeAdapter(actions=actions, result=final), request)

    assert [observation.status for _, observation in recorder.pairs()] == [
        ToolStatus.FAILED,
        ToolStatus.SUCCEEDED,
    ]
    assert [call.input for call, _ in recorder.pairs()] == [
        {"path": "src/generated/nested/app.py"},
        {"path": "src/app.py"},
    ]
    assert len(fake_probe.attempts) == 2
    assert result is final


@pytest.mark.parametrize(
    "extra_grant", [False, True], ids=["ordinary-grant", "additional-exact-grant"]
)
def test_t04_denial_wins_over_matching_narrow_approval_and_additional_grants(
    extra_grant: bool,
) -> None:
    denied_path = "docs/team/draft.md"
    allowed_path = "docs/team/review.md"
    outside_approval = "docs/other.md"
    denial = ToolRequest("edit_file", (denied_path,))
    added = (denial,) if extra_grant else ()
    request = file_request(
        available=(ToolRequest("edit_file", ("docs/",)), *added),
        approved=(ToolRequest("edit_file", ("docs/team/",)), *added),
        denied=(denial,),
    )
    paths = (denied_path, allowed_path, outside_approval)
    actions = [
        FakeAction("edit_file", input={"path": path, "old": "before", "new": "after"})
        for path in paths
    ]
    recorder, result = run_fake(FakeAdapter(actions=actions), request)

    pairs = recorder.pairs()
    assert [call.input for call, _ in pairs] == [
        {"path": path, "old": "before", "new": "after"} for path in paths
    ]
    denied, allowed, unapproved = [observation for _, observation in pairs]
    assert denied.status is ToolStatus.FAILED
    assert isinstance(denied.output, str) and "explicitly denied" in denied.output
    assert allowed.status is ToolStatus.SUCCEEDED
    assert unapproved.status is ToolStatus.FAILED
    assert (
        isinstance(unapproved.output, str) and "requires approval" in unapproved.output
    )
    assert result.status is ExecutionStatus.FAILED and result.error == denied.output


def test_t04_null_input_is_observed_but_cannot_authorize_a_read() -> None:
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction("read_file", input=None)]), file_request()
    )
    ((call, observation),) = recorder.pairs()
    assert call.input is None
    assert observation.status is ToolStatus.FAILED
    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None and "usable file path" in result.error


@pytest.mark.parametrize(
    ("directory", "target"),
    [("/repo", "docs/.."), ("/repo", "/repo"), ("/repo/docs", "..")],
    ids=["lexical-root", "absolute-root", "known-ancestor"],
)
def test_t04_known_directories_cannot_be_used_as_file_targets(
    directory: str, target: str
) -> None:
    request = file_request(
        directory=directory, available=(ToolRequest("read_file", ("/repo",)),)
    )
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction("read_file", input={"path": target})]), request
    )

    ((call, observation),) = recorder.pairs()
    assert call.input == {"path": target}
    assert observation.status is ToolStatus.FAILED
    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None and "usable file path" in result.error
    assert observation.output == result.error


@pytest.mark.parametrize("tool_id", ["read_file", "edit_file", "write_file"])
@pytest.mark.parametrize(
    "target",
    ["docs/", "docs/.", "docs/sub/.."],
    ids=["trailing-separator", "terminal-dot", "terminal-parent"],
)
def test_t04_directory_spelling_cannot_be_used_as_a_file_target(
    tool_id: str, target: str
) -> None:
    grant = ToolRequest(tool_id, ("docs/",))
    request = file_request(
        directory="/repo",
        available=(grant,),
        approved=(grant,) if tool_id != "read_file" else (),
    )
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction(tool_id, input={"path": target})]), request
    )

    ((call, observation),) = recorder.pairs()
    assert call.tool_name == tool_id
    assert call.input == {"path": target}
    assert observation.status is ToolStatus.FAILED
    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None and "usable file path" in result.error
    assert observation.output == result.error


@pytest.mark.parametrize("tool_id", ["read_file", "edit_file", "write_file"])
@pytest.mark.parametrize(
    "target", ["docs", "./docs", "/repo/docs"], ids=["bare", "relative-dot", "absolute"]
)
def test_t04_explicit_directory_scope_blocks_equivalent_file_targets(
    tool_id: str, target: str
) -> None:
    grant = ToolRequest(tool_id, ("docs/",))
    request = file_request(
        directory="/repo",
        available=(grant,),
        approved=(grant,) if tool_id != "read_file" else (),
    )
    payload: dict[str, JsonValue] = {"path": target}
    if tool_id == "edit_file":
        payload.update({"old": "before", "new": "after"})
    elif tool_id == "write_file":
        payload["content"] = "replacement text"
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction(tool_id, input=payload)]), request
    )

    ((call, observation),) = recorder.pairs()
    assert call.tool_name == tool_id and call.input == payload
    assert call.tool_call_id == observation.tool_call_id == "call-1"
    assert observation.status is ToolStatus.FAILED
    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None and "usable file path" in result.error
    assert observation.output == result.error


@pytest.mark.parametrize(
    ("group", "declaration", "directory_path"),
    [
        ("available", ToolRequest("read_file", ("docs/.",)), "/repo/docs"),
        ("auto_approved", ToolRequest("edit_file", ("./docs/",)), "/repo/docs"),
        ("disallowed", ToolRequest("write_file", ("/repo/docs/sub/..",)), "/repo/docs"),
        (
            "disallowed",
            ToolRequest("write_file", ("docs/private/",)),
            "/repo/docs/private",
        ),
    ],
    ids=[
        "available",
        "approval-other-tool",
        "denial-other-tool",
        "nested-scope-ancestor",
    ],
)
def test_t04_matching_grant_cannot_convert_a_known_directory_to_a_file(
    fake_probe: FakeProbe, group: str, declaration: ToolRequest, directory_path: str
) -> None:
    exact_grant = ToolRequest("read_file", ("docs",))
    request = file_request(
        available=(exact_grant, declaration)
        if group == "available"
        else (exact_grant,),
        approved=(declaration,) if group == "auto_approved" else (),
        denied=(declaration,) if group == "disallowed" else (),
    )
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction("read_file", input={"path": "docs"})]), request
    )

    ((call, observation),) = recorder.pairs()
    assert call.input == {"path": "docs"}
    assert observation.status is ToolStatus.FAILED
    assert result.status is ExecutionStatus.FAILED
    assert result.error is not None and "got a directory" in result.error
    options = fake_probe.sessions[0].options
    directory = Path(directory_path)
    groups = {
        "available": options.available,
        "auto_approved": options.auto_approved,
        "disallowed": options.disallowed,
    }
    actual_paths = {
        name: [path for rule in rules for path in rule.directory_paths]
        for name, rules in groups.items()
    }
    assert actual_paths == {
        name: [directory] if name == group else [] for name in groups
    }


@pytest.mark.parametrize(
    ("scope", "target"),
    [("docs/", "docs/LICENSE"), ("README", "README")],
    ids=["extensionless-descendant", "exact-extensionless-file"],
)
def test_t04_extensionless_files_remain_usable(scope: str, target: str) -> None:
    request = file_request(available=(ToolRequest("read_file", (scope,)),))
    recorder, result = run_fake(
        FakeAdapter(actions=[FakeAction("read_file", input={"path": target})]), request
    )

    ((call, observation),) = recorder.pairs()
    assert call.input == {"path": target}
    assert observation.status is ToolStatus.SUCCEEDED
    assert result.status is ExecutionStatus.COMPLETED


@pytest.mark.parametrize("tool_id", ["read_file", "edit_file", "write_file"])
def test_t04_intermediate_parent_component_preserves_file_scope(tool_id: str) -> None:
    grant = ToolRequest(tool_id, ("docs/",))
    request = file_request(
        directory="/repo",
        available=(grant,),
        approved=(grant,) if tool_id != "read_file" else (),
    )
    paths = ("docs/sub/../guide.md", "docs/../outside.md")
    actions = [FakeAction(tool_id, input={"path": path}) for path in paths]
    recorder, _ = run_fake(FakeAdapter(actions=actions), request)

    assert [call.input for call, _ in recorder.pairs()] == [
        {"path": path} for path in paths
    ]
    assert [observation.status for _, observation in recorder.pairs()] == [
        ToolStatus.SUCCEEDED,
        ToolStatus.FAILED,
    ]


@pytest.mark.parametrize(
    ("scope", "allowed_path", "blocked_path"),
    [
        ("docs/guide.md", "docs/guide.md", "docs/guide.md.bak"),
        ("docs", "docs/nested/guide.md", "docs-old/guide.md"),
    ],
    ids=["exact-file", "directory-components"],
)
def test_t04_scope_matches_only_whole_path_components(
    fake_probe: FakeProbe, scope: str, allowed_path: str, blocked_path: str
) -> None:
    grant = ToolRequest("read_file", (scope,))
    request = file_request(available=(grant,))
    actions = [
        FakeAction("read_file", input={"path": path})
        for path in (allowed_path, blocked_path)
    ]
    recorder, result = run_fake(FakeAdapter(actions=actions), request)
    assert fake_probe.declarations[0] is grant
    assert [rule.paths for rule in fake_probe.sessions[0].options.available] == [
        (Path("/repo") / scope,)
    ]
    assert [observation.status for _, observation in recorder.pairs()] == [
        ToolStatus.SUCCEEDED,
        ToolStatus.FAILED,
    ]
    assert result.status is ExecutionStatus.FAILED


def test_t04_public_resolver_and_relative_working_directory_preserve_group_meaning(
    fake_probe: FakeProbe, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    tmp_path = tmp_path.resolve()
    origin = tmp_path / "process"
    origin.mkdir()
    monkeypatch.chdir(origin)
    declared = ToolRequest("read_file", ("docs/./sub/..", "shared"))
    approval = ToolRequest("edit_file", ("docs",))
    request = file_request(
        available=(declared, approval),
        approved=(declared, approval),
        denied=(declared,),
        directory="work/../checkout",
    )
    adapter = FakeAdapter(
        actions=[
            FakeAction("read_file"),
            FakeAction("edit_file"),
            FakeAction("read_file", input={"path": "outside.md"}),
        ]
    )
    binding = adapter.resolve_tool(declared)
    assert binding.tool_id == "read_file" and binding.scopes is declared.values
    assert fake_probe.sessions == fake_probe.attempts == []
    fake_probe.declarations.clear()

    def move_process_during_first_resolution(_declaration: ToolRequest) -> None:
        if len(fake_probe.declarations) == 1:
            assert fake_probe.attempts == fake_probe.sessions == []
            monkeypatch.chdir(tmp_path)

    fake_probe.before_resolve = move_process_during_first_resolution
    recorder, _ = run_fake(adapter, request)

    prepared = fake_probe.sessions[0].options
    base = origin / "checkout"
    assert Path.cwd() == tmp_path
    assert prepared.working_directory == base
    read_paths = (base / "docs", base / "shared")
    edit_paths = (base / "docs",)
    assert [(rule.tool_id, rule.paths) for rule in prepared.available] == [
        ("read_file", read_paths),
        ("edit_file", edit_paths),
    ]
    assert [(rule.tool_id, rule.paths) for rule in prepared.auto_approved] == [
        ("read_file", read_paths),
        ("edit_file", edit_paths),
    ]
    assert [(rule.tool_id, rule.paths) for rule in prepared.disallowed] == [
        ("read_file", read_paths)
    ]
    for actual, expected in zip(
        fake_probe.declarations,
        (declared, approval, declared, approval, declared),
        strict=True,
    ):
        assert actual is expected
    assert [item.status for _, item in recorder.pairs()] == [
        ToolStatus.FAILED,
        ToolStatus.SUCCEEDED,
        ToolStatus.FAILED,
    ]
    assert "explicitly denied" in str(recorder.pairs()[0][1].output)
    assert "unavailable" in str(recorder.pairs()[2][1].output)
    assert declared.values == ("docs/./sub/..", "shared")
    assert request.settings.system.working_directory == "work/../checkout"


def test_t04_scoped_write_binding_prepares_without_performing_actions(
    fake_probe: FakeProbe,
) -> None:
    write = ToolRequest("write_file", ("src",))
    denial = ToolRequest("write_file", ("src/generated",))
    request = file_request(available=(write,), denied=(denial,))

    async def verify_prepared_before_start(_options: object) -> None:
        assert (
            fake_probe.declarations[0] is write and fake_probe.declarations[1] is denial
        )
        assert fake_probe.sessions == fake_probe.attempts == fake_probe.messages == []

    fake_probe.before_start = verify_prepared_before_start
    recorder, result = run_fake(FakeAdapter(actions=()), request)

    options = fake_probe.sessions[0].options
    assert [(rule.tool_id, rule.paths) for rule in options.available] == [
        ("write_file", (Path("/repo/src"),))
    ]
    assert [(rule.tool_id, rule.paths) for rule in options.disallowed] == [
        ("write_file", (Path("/repo/src/generated"),))
    ]
    assert options.auto_approved == ()
    assert fake_probe.attempts == recorder.pairs() == []
    assert result.status is ExecutionStatus.COMPLETED
    assert request.settings.tools.available == (write,)
    assert request.settings.permissions.disallowed == (denial,)


class ReviewRole(Agent):
    def __init__(self, recorder: Recorder) -> None:
        self.recorder = recorder

    async def handle_event(self, event: AgentEvent) -> None:
        await self.recorder.handle(event)

    async def run_review(
        self, adapter: FakeAdapter, request: ExecutionRequest
    ) -> ExecutionResult:
        try:
            return await Harness(adapter).run(request, on_event=self.handle_event)
        except ToolResolutionError as error:
            error.add_note("Role: Reviewer")
            raise


@pytest.mark.parametrize(
    "after_coder", [False, True], ids=["standalone", "after-coder"]
)
@pytest.mark.parametrize("capability", ["unknown-tool", "unenforceable-denial"])
def test_t04_reviewer_receives_original_resolution_error_before_startup(
    fake_probe: FakeProbe, after_coder: bool, capability: str
) -> None:
    adapter = FakeAdapter(actions=[FakeAction("read_file")])
    coder_state = None
    if after_coder:
        coder_recorder, coder_result = run_fake(adapter, file_request())
        coder_state = (coder_recorder, coder_result, list(coder_recorder.events))
        assert coder_result.status is ExecutionStatus.COMPLETED
    counts_before = (
        len(fake_probe.sessions),
        len(fake_probe.attempts),
        len(fake_probe.messages),
        len(fake_probe.releases),
        len(fake_probe.returns),
    )
    valid = ToolRequest("read_file", ("docs",))
    if capability == "unknown-tool":
        offending = ToolRequest("raed_file", ("docs",))
        request = file_request(available=(valid, offending))
        reason = "unknown tool"
    else:
        offending = ToolRequest("read_file", ("docs/private",))
        fake_probe.unsupported_scope = offending
        request = file_request(available=(valid,), denied=(offending,))
        reason = "cannot enforce scope"
    recorder = Recorder()

    with pytest.raises(ToolResolutionError) as caught:
        asyncio.run(ReviewRole(recorder).run_review(adapter, request))

    assert recorder.events == [ExecutionStarted()]
    assert len(fake_probe.entries) == (2 if after_coder else 1)
    assert fake_probe.entries[-1] is request
    assert (
        fake_probe.declarations[-2] is valid
        and fake_probe.declarations[-1] is offending
    )
    assert len(fake_probe.declarations) == 2
    assert (
        len(fake_probe.sessions),
        len(fake_probe.attempts),
        len(fake_probe.messages),
        len(fake_probe.releases),
        len(fake_probe.returns),
    ) == counts_before
    assert caught.value is fake_probe.resolution_errors[0] is fake_probe.failures[0]
    assert "FakeAdapter" in str(caught.value) and reason in str(caught.value)
    assert repr(offending) in str(caught.value)
    assert caught.value.__notes__ == ["Role: Reviewer"]
    if coder_state is not None:
        coder_recorder, coder_result, coder_events = coder_state
        assert coder_recorder.events == coder_events
        coder_recorder.assert_finished(coder_result)


@pytest.mark.parametrize("group", ["approval", "denial"])
def test_t04_nul_scope_is_rejected_before_normalization_or_startup(
    fake_probe: FakeProbe, group: str
) -> None:
    grant = ToolRequest("edit_file", ("docs",))
    if group == "approval":
        offending = ToolRequest("edit_file", ("docs/not\0a-file/..",))
        request = file_request(available=(grant,), approved=(offending,))
    else:
        offending = ToolRequest("edit_file", ("docs/private\0",))
        request = file_request(
            available=(grant,), approved=(grant,), denied=(offending,)
        )
    adapter = FakeAdapter(
        actions=[FakeAction("edit_file", input={"path": "docs/private"})]
    )
    recorder = Recorder()

    with pytest.raises(ToolResolutionError, match="NUL") as direct:
        adapter.resolve_tool(offending)
    with pytest.raises(ToolResolutionError, match="NUL") as caught:
        asyncio.run(Harness(adapter).run(request, on_event=recorder.handle))

    assert "FakeAdapter" in str(direct.value) and repr(offending) in str(direct.value)
    assert "FakeAdapter" in str(caught.value) and repr(offending) in str(caught.value)
    assert caught.value is fake_probe.resolution_errors[-1] is fake_probe.failures[0]
    assert fake_probe.declarations[-1] is offending
    assert fake_probe.entries == [request]
    assert recorder.events == [ExecutionStarted()]
    assert fake_probe.sessions == fake_probe.messages == fake_probe.attempts == []


@pytest.mark.parametrize(
    "directory",
    ["/repo/unusable\0directory/..", "unusable\0directory/.."],
    ids=["absolute", "relative"],
)
def test_t04_nul_working_directory_is_rejected_before_preparation(
    fake_probe: FakeProbe, directory: str
) -> None:
    denial = ToolRequest("read_file", ("private",))
    request = file_request(directory=directory, denied=(denial,))
    assert request.settings.system.working_directory == directory
    assert request.settings.tools.available is None
    adapter = FakeAdapter(actions=[FakeAction("read_file")])
    recorder = Recorder()

    with pytest.raises(
        ValueError, match="FakeAdapter working directory.*NUL"
    ) as caught:
        asyncio.run(Harness(adapter).run(request, on_event=recorder.handle))

    assert repr(directory) in str(caught.value)
    assert fake_probe.failures[0] is caught.value
    assert fake_probe.entries == [request]
    assert recorder.events == [ExecutionStarted()]
    assert fake_probe.declarations == fake_probe.sessions == fake_probe.releases == []
    assert fake_probe.messages == fake_probe.attempts == fake_probe.returns == []


@pytest.mark.parametrize(("tier", "effort"), list(product(ModelTier, ModelEffort)))
def test_t04_requested_model_tier_and_effort_are_independent(
    fake_probe: FakeProbe, tier: ModelTier, effort: ModelEffort
) -> None:
    system = SystemSettings("/repo", " Keep these instructions. ")
    model = ModelSettings(tier, effort)
    request = ExecutionRequest(
        "Model preparation", ExecutionSettings(model=model, system=system)
    )
    run_fake(FakeAdapter(actions=()), request)
    options = fake_probe.sessions[0].options
    assert options.model == f"fake-{tier.value}"
    assert options.effort is effort
    assert options.system_instructions == (
        "Simulate the configured actions.",
        " Keep these instructions. ",
    )
    assert request.settings.model is model and request.settings.system is system


def test_t04_omitted_model_settings_use_medium_medium(fake_probe: FakeProbe) -> None:
    run_fake(FakeAdapter(actions=()), ExecutionRequest("Defaults"))
    options = fake_probe.sessions[0].options
    assert options.model == "fake-medium" and options.effort is ModelEffort.MEDIUM
    assert options.system_instructions == ("Simulate the configured actions.",)


def test_t04_rejects_unsupported_explicit_effort_before_starting(
    fake_probe: FakeProbe, monkeypatch: pytest.MonkeyPatch
) -> None:
    profile = fake._MODEL_EFFORTS  # pyright: ignore[reportPrivateUsage]
    monkeypatch.setitem(
        profile, "fake-medium", frozenset({ModelEffort.LOW, ModelEffort.MEDIUM})
    )
    adapter = FakeAdapter(actions=())
    harness = Harness(adapter)
    permitted = ExecutionRequest(
        "Medium effort control",
        ExecutionSettings(model=ModelSettings(ModelTier.MEDIUM, ModelEffort.MEDIUM)),
    )
    run_fake(adapter, permitted)
    request = ExecutionRequest(
        "High effort unsupported",
        ExecutionSettings(model=ModelSettings(ModelTier.MEDIUM, ModelEffort.HIGH)),
    )
    recorder = Recorder()

    with pytest.raises(ValueError, match="medium tier.*high effort"):
        asyncio.run(harness.run(request, on_event=recorder.handle))

    assert recorder.events == [ExecutionStarted()]
    assert len(fake_probe.entries) == 2 and fake_probe.entries[-1] is request
    assert [session.options.task for session in fake_probe.sessions] == [permitted.task]
    assert len(fake_probe.messages) == 1
    assert fake_probe.attempts == []


def test_t04_lexical_targets_are_simulated_without_file_access(
    fake_probe: FakeProbe, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = Path("/repo")
    attempted_access: list[tuple[str, Path]] = []
    protected = {
        root / path for path in ("docs/guide.md", "outside/guide.md", "docs/write.md")
    }

    def trap_access(operation: str, file: object) -> None:
        if not isinstance(file, (str, bytes, os.PathLike)):
            return
        supplied_path = os.fsdecode(
            cast("str | bytes | os.PathLike[str] | os.PathLike[bytes]", file)
        )
        path = Path(os.path.normpath(root / supplied_path))
        if path in protected:
            attempted_access.append((operation, path))
            raise AssertionError(f"Unexpected file access: {operation} {path}")

    # Trap file descriptors, regular open, and Path.open/read_text/write_text via io.open.
    def observe_open(
        operation: str, original: Callable[..., object]
    ) -> Callable[..., object]:
        def trapped(*args: object, **kwargs: object) -> object:
            file = args[0] if args else kwargs.get("file", kwargs.get("path"))
            trap_access(operation, file)
            return original(*args, **kwargs)

        return trapped

    monkeypatch.setattr(builtins, "open", observe_open("builtins.open", builtins.open))
    monkeypatch.setattr(io, "open", observe_open("io.open", io.open))
    monkeypatch.setattr(os, "open", observe_open("os.open", os.open))

    read = ToolRequest("read_file", ("docs",))
    write = ToolRequest("write_file", ("docs",))
    request = file_request(available=(read, write), approved=(write,))
    recorder, _ = run_fake(
        FakeAdapter(
            actions=[
                FakeAction("read_file", input={"path": "docs/sub/../guide.md"}),
                FakeAction("read_file", input={"path": "docs/../outside/guide.md"}),
                FakeAction(
                    "write_file", input={"path": "docs/write.md", "content": "virtual"}
                ),
            ]
        ),
        request,
    )

    assert fake_probe.sessions[0].options.working_directory == root
    assert [observation.status for _, observation in recorder.pairs()] == [
        ToolStatus.SUCCEEDED,
        ToolStatus.FAILED,
        ToolStatus.SUCCEEDED,
    ]
    assert len(fake_probe.attempts) == 3
    assert attempted_access == []


def test_t04_virtual_write_creates_or_changes_nothing(tmp_path: Path) -> None:
    missing_target = tmp_path / "new.md"
    sentinel_target = tmp_path / "existing.md"
    sentinel_target.write_text("prior content", encoding="utf-8")
    write = ToolRequest("write_file")
    request = file_request(
        available=(ToolRequest("read_file"), write),
        approved=(write,),
        directory=str(tmp_path),
    )

    recorder, result = run_fake(
        FakeAdapter(
            actions=[
                FakeAction("read_file", input={"path": missing_target.name}),
                FakeAction(
                    "write_file", input={"path": missing_target.name, "content": "new"}
                ),
                FakeAction(
                    "write_file",
                    input={"path": sentinel_target.name, "content": "replacement"},
                ),
            ]
        ),
        request,
    )

    assert result.status is ExecutionStatus.COMPLETED
    assert len(recorder.pairs()) == 3
    assert all(
        observation.status is ToolStatus.SUCCEEDED
        for _, observation in recorder.pairs()
    )
    assert not missing_target.exists()
    assert sentinel_target.read_text(encoding="utf-8") == "prior content"
