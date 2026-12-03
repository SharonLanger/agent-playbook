"""ABC, typing and dependency-isolation acceptance for Stage 04 M1."""

import asyncio
import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent
from typing import TypedDict, assert_type, cast

import pytest

from agent_playbook.agents.agent import Agent
from agent_playbook.execution.contracts.event_handler import EventHandler
from agent_playbook.execution.contracts.event_mapper import EventMapper
from agent_playbook.execution.contracts.execution_adapter import (
    ExecutionAdapter,
    ToolResolutionError,
)
from agent_playbook.execution.events import AgentEvent, TextProduced
from agent_playbook.execution.model_settings import (
    ModelEffort,
    ModelSettings,
    ModelTier,
)
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult, ExecutionStatus
from agent_playbook.execution.settings import ExecutionSettings
from agent_playbook.execution.tool_settings import ToolRequest, ToolSettings


@dataclass(frozen=True)
class StubBinding:
    tool_id: str
    values: tuple[str, ...] | None


class NoOpRole(Agent):
    async def handle_event(self, event: AgentEvent) -> None:
        pass


class RoleWithoutHandler(Agent):
    pass


class StubMapper(EventMapper[tuple[str, ...]]):
    def map(self, message: tuple[str, ...]) -> list[AgentEvent]:
        return [TextProduced(str(index), text) for index, text in enumerate(message)]


class MapperWithoutMap(EventMapper[str]):
    pass


class AdapterWithoutRun(ExecutionAdapter[StubBinding]):
    def resolve_tool(self, request: ToolRequest) -> StubBinding:
        return StubBinding(request.tool_id, request.values)


class AdapterWithoutResolver(ExecutionAdapter[StubBinding]):
    async def run(
        self, request: ExecutionRequest, *, on_event: EventHandler
    ) -> ExecutionResult:
        return ExecutionResult(ExecutionStatus.COMPLETED)


class StubAdapter(ExecutionAdapter[StubBinding]):
    def __init__(self) -> None:
        self.received_requests: list[ExecutionRequest] = []
        self.resolved_requests: list[ToolRequest] = []
        self.event = TextProduced("review", "Reviewed")
        self.result = ExecutionResult(ExecutionStatus.COMPLETED, final_text="Reviewed")

    def resolve_tool(self, request: ToolRequest) -> StubBinding:
        self.resolved_requests.append(request)
        if request.tool_id != "read_file":
            raise ToolResolutionError(f"Unknown tool in {request!r}")
        if request.values != ("docs",) and request.values != ("README.md", "docs"):
            raise ToolResolutionError(f"Cannot enforce the scope of {request!r}")
        return StubBinding(request.tool_id, request.values)

    async def run(
        self, request: ExecutionRequest, *, on_event: EventHandler
    ) -> ExecutionResult:
        self.received_requests.append(request)
        await on_event(self.event)
        return self.result


@pytest.mark.parametrize(
    ("factory", "missing"),
    [
        (RoleWithoutHandler, "handle_event"),
        (MapperWithoutMap, "map"),
        (AdapterWithoutRun, "run"),
        (AdapterWithoutResolver, "resolve_tool"),
    ],
)
def test_t01_t16_incomplete_classes_are_abstract(
    factory: Callable[[], object], missing: str
) -> None:
    with pytest.raises(TypeError, match=missing):
        factory()


def test_t01_t02_complete_stubs_honor_the_contract() -> None:
    role: Agent = NoOpRole()
    callback: EventHandler = role.handle_event
    adapter: ExecutionAdapter[StubBinding] = StubAdapter()
    mapper: EventMapper[tuple[str, ...]] = StubMapper()

    assert asyncio.run(callback(TextProduced("no-op", ""))) is None
    assert asyncio.run(
        adapter.run(ExecutionRequest("Review docs"), on_event=callback)
    ) == (ExecutionResult(ExecutionStatus.COMPLETED, final_text="Reviewed"))
    assert mapper.map(()) == []
    assert mapper.map(("first", "second")) == [
        TextProduced("0", "first"),
        TextProduced("1", "second"),
    ]


_POSITIVE_TYPES = dedent("""\
    # pyright: strict
    from typing import assert_type

    from agent_playbook.agents.agent import Agent
    from agent_playbook.execution.contracts.event_handler import EventHandler
    from agent_playbook.execution.contracts.event_mapper import EventMapper
    from agent_playbook.execution.contracts.execution_adapter import ExecutionAdapter
    from agent_playbook.execution.events import AgentEvent, TextProduced
    from agent_playbook.execution.request import ExecutionRequest
    from agent_playbook.execution.result import ExecutionResult, ExecutionStatus
    from agent_playbook.execution.tool_settings import ToolRequest

    class Role(Agent):
        async def handle_event(self, event: AgentEvent) -> None:
            pass

    class Mapper(EventMapper[str]):
        def map(self, message: str) -> list[AgentEvent]:
            return [TextProduced("text", message)]

    class Adapter(ExecutionAdapter[str]):
        def resolve_tool(self, request: ToolRequest) -> str:
            return request.tool_id

        async def run(
            self, request: ExecutionRequest, *, on_event: EventHandler
        ) -> ExecutionResult:
            await on_event(TextProduced("text", request.task))
            return ExecutionResult(ExecutionStatus.COMPLETED)

    async def invoke(adapter: ExecutionAdapter[str], request: ExecutionRequest) -> None:
        assert_type(adapter.resolve_tool(ToolRequest("read_file")), str)
        assert_type(await adapter.run(request, on_event=Role().handle_event), ExecutionResult)
    """)

_NEGATIVE_TYPES = dedent("""\

    def sync_handler(event: AgentEvent) -> None:
        pass

    async def invalid_calls(
        adapter: ExecutionAdapter[str], request: ExecutionRequest,
    ) -> None:
        await adapter.run(request, Role().handle_event)  # reportCallIssue
        await adapter.run(request, on_event=Role().handle_event, resolved_tools=())  # reportCallIssue
        await adapter.run(request, on_event=sync_handler)  # reportArgumentType

    class InvalidMapper(EventMapper[str]):
        def map(self, message: str) -> list[str]:  # reportIncompatibleMethodOverride
            return [message]

    class InvalidAdapter(ExecutionAdapter[str]):
        def resolve_tool(self, request: ToolRequest) -> str:
            return request.tool_id

        async def run(  # reportIncompatibleMethodOverride
            self, request: ExecutionRequest, *,
            on_event: EventHandler, resolved_tools: tuple[str, ...],
        ) -> ExecutionResult:
            return ExecutionResult(ExecutionStatus.COMPLETED)
    """)


class DiagnosticPosition(TypedDict):
    line: int


class DiagnosticRange(TypedDict):
    start: DiagnosticPosition


class Diagnostic(TypedDict):
    file: str
    severity: str
    rule: str
    range: DiagnosticRange


class PyrightReport(TypedDict):
    generalDiagnostics: list[Diagnostic]


def run_pyright(source: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pyright",
            "--outputjson",
            "--pythonpath",
            sys.executable,
            str(source),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_t02_static_contract_diagnostics(tmp_path: Path) -> None:
    valid = tmp_path / "valid_s04_m1_contract.py"
    valid.write_text(_POSITIVE_TYPES, encoding="utf-8")
    positive_result = run_pyright(valid)
    assert positive_result.returncode == 0, (
        positive_result.stdout + positive_result.stderr
    )
    positive_report = cast(PyrightReport, json.loads(positive_result.stdout))
    assert positive_report["generalDiagnostics"] == []

    invalid = tmp_path / "invalid_s04_m1_contract.py"
    invalid_source = _POSITIVE_TYPES + _NEGATIVE_TYPES
    invalid.write_text(invalid_source, encoding="utf-8")
    negative_result = run_pyright(invalid)
    assert negative_result.returncode == 1, (
        negative_result.stdout + negative_result.stderr
    )
    negative_report = cast(PyrightReport, json.loads(negative_result.stdout))
    errors = [
        diagnostic
        for diagnostic in negative_report["generalDiagnostics"]
        if diagnostic["severity"] == "error"
    ]
    expected = {
        (line_number, line.split("# ")[1])
        for line_number, line in enumerate(invalid_source.splitlines())
        if "# report" in line
    }
    assert errors and all(Path(error["file"]) == invalid for error in errors)
    assert {
        (error["range"]["start"]["line"], error["rule"]) for error in errors
    } == expected, negative_result.stdout


def test_t07_contracts_import_and_deliver_an_event_standalone() -> None:
    source_root = Path(__file__).resolve().parents[2] / "src"
    script = dedent("""\
        import sys
        from importlib.abc import MetaPathFinder

        attempted = []

        class StandaloneImports(MetaPathFinder):
            def find_spec(self, fullname, path=None, target=None):
                parts = fullname.split(".")
                if parts[0] in sys.stdlib_module_names:
                    return None
                if fullname == "agent_playbook" or (
                    parts[0] == "agent_playbook" and parts[1] in {"agents", "execution"}
                ):
                    return None
                attempted.append(fullname)
                raise ImportError(f"Unexpected import: {fullname}")

        sys.meta_path.insert(0, StandaloneImports())
        sys.path.insert(0, sys.argv[1])

        import asyncio

        from agent_playbook.agents.agent import Agent
        from agent_playbook.execution.contracts.event_handler import EventHandler
        from agent_playbook.execution.contracts.event_mapper import EventMapper
        from agent_playbook.execution.contracts.execution_adapter import ExecutionAdapter
        from agent_playbook.execution.events import AgentEvent, TextProduced
        from agent_playbook.execution.request import ExecutionRequest

        class Role(Agent):
            async def handle_event(self, event: AgentEvent) -> None:
                self.event = event

        request = ExecutionRequest("Review docs")
        role = Role()
        handler: EventHandler = role.handle_event
        event = TextProduced("text-1", request.task)
        asyncio.run(handler(event))
        assert role.event is event
        assert attempted == [], attempted
        """)
    completed = subprocess.run(
        [sys.executable, "-I", "-S", "-c", script, str(source_root)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr


def test_t06_t16_binding_and_resolution_errors_without_native_startup() -> None:
    adapter: ExecutionAdapter[StubBinding] = StubAdapter()
    request = ToolRequest("read_file", ("docs",))
    binding = assert_type(adapter.resolve_tool(request), StubBinding)
    assert binding.tool_id == "read_file"
    assert binding.values == ("docs",)

    with pytest.raises(ToolResolutionError, match="Unknown tool.*raed_file"):
        adapter.resolve_tool(ToolRequest("raed_file", ("docs",)))
    with pytest.raises(ToolResolutionError, match="Cannot enforce.*private"):
        adapter.resolve_tool(ToolRequest("read_file", ("private",)))


def test_t17_resolver_takes_the_configured_request_unchanged() -> None:
    tools = (ToolRequest("read_file", ("README.md", "docs")),)
    settings = ExecutionSettings(tools=ToolSettings(available=tools))
    assert ExecutionRequest("Review design", settings).settings is settings
    assert ExecutionRequest("Review results", settings).settings is settings
    configured = settings.tools.available
    assert configured is not None

    stub = StubAdapter()
    adapter: ExecutionAdapter[StubBinding] = stub
    assert adapter.resolve_tool(configured[0]) == StubBinding(
        "read_file", ("README.md", "docs")
    )
    assert stub.resolved_requests[0] is tools[0]


def test_t18_request_carries_independent_model_choices_through_run() -> None:
    stub = StubAdapter()
    adapter: ExecutionAdapter[StubBinding] = stub
    request = ExecutionRequest(
        "Review docs",
        ExecutionSettings(model=ModelSettings(ModelTier.MEDIUM, ModelEffort.HIGH)),
    )
    observed: list[AgentEvent] = []

    async def handle_event(event: AgentEvent) -> None:
        observed.append(event)

    result = asyncio.run(adapter.run(request, on_event=handle_event))
    received = stub.received_requests[0]
    assert received is request
    assert received.settings.model.tier is ModelTier.MEDIUM
    assert received.settings.model.effort is ModelEffort.HIGH
    assert result is stub.result
    assert observed == [stub.event]
