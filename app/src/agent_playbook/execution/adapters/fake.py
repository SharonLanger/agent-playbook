"""Scripted execution with invocation-local options and virtual file tools."""

from asyncio import sleep
from dataclasses import dataclass
from enum import Enum, auto
from os.path import abspath, basename, normpath
from pathlib import Path
from sys import float_info
from traceback import format_exception
from typing import cast

from agent_playbook.execution.adapters.fake_mapper import (
    FakeAssistantMessage,
    FakeEventMapper,
    FakeMessage,
    FakeMetadata,
    FakeOutcome,
    FakeTextBlock,
    FakeToolResult,
    FakeToolUseBlock,
)
from agent_playbook.execution.contracts.event_handler import EventHandler
from agent_playbook.execution.contracts.execution_adapter import (
    ExecutionAdapter,
    ToolResolutionError,
)
from agent_playbook.execution.events import (
    FrozenJsonValue,
    JsonValue,
    _freeze_json,  # pyright: ignore[reportPrivateUsage]  # Reuse M1 payload validation.
    to_json_value,
)
from agent_playbook.execution.model_settings import ModelEffort, ModelTier
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult, ExecutionStatus
from agent_playbook.execution.tool_settings import ToolRequest

_FILE_TOOLS = ("read_file", "edit_file", "write_file")
_MODEL_NAMES = {tier: f"fake-{tier.value}" for tier in ModelTier}
_MODEL_EFFORTS = {model: frozenset(ModelEffort) for model in _MODEL_NAMES.values()}
_SYSTEM_INSTRUCTIONS = ("Simulate the configured actions.",)


def _is_directory_spelling(path: str) -> bool:
    # Normalization removes trailing separators and terminal dot components.
    return basename(path) in ("", ".", "..")


class _Omitted(Enum):
    VALUE = auto()


@dataclass(frozen=True, init=False, eq=False)
class FakeAction:
    """One simulated tool call with independently optional JSON payloads."""

    tool_name: str
    _input: FrozenJsonValue
    _output: FrozenJsonValue

    def __init__(
        self,
        tool_name: str,
        *,
        input: dict[str, JsonValue] | None | _Omitted = _Omitted.VALUE,
        output: JsonValue | _Omitted = _Omitted.VALUE,
    ) -> None:
        if not isinstance(cast(object, tool_name), str):
            raise TypeError("FakeAction.tool_name must be a string")
        if not tool_name.strip():
            raise ValueError("FakeAction.tool_name must be nonblank")
        if input is _Omitted.VALUE:
            input = {"path": "docs/example.md"}
            if tool_name == "write_file":
                input["content"] = "example"
            elif tool_name == "edit_file":
                input.update({"old": "before", "new": "after"})
        elif input is not None and not isinstance(cast(object, input), dict):
            raise TypeError("FakeAction.input must be a JSON object (dict) or None")
        if output is _Omitted.VALUE:
            output = f"{tool_name} completed"

        object.__setattr__(self, "tool_name", tool_name)
        object.__setattr__(self, "_input", _freeze_json(input, "FakeAction.input"))
        object.__setattr__(self, "_output", _freeze_json(output, "FakeAction.output"))

    def _tool_use(self, call_id: str) -> FakeToolUseBlock:
        # Construction validated that the snapshot is an object or null.
        payload = cast("dict[str, JsonValue] | None", to_json_value(self._input))
        return FakeToolUseBlock(call_id, self.tool_name, payload)

    def _successful_output(self) -> JsonValue:
        return to_json_value(self._output)


@dataclass(frozen=True)
class _FakeToolBinding:
    tool_id: str
    scopes: tuple[str, ...] | None


@dataclass(frozen=True)
class _FileRule:
    tool_id: str
    paths: tuple[Path, ...]
    directory_paths: tuple[Path, ...] = ()

    def matches(self, tool_id: str, target: Path) -> bool:
        return self.tool_id == tool_id and any(
            target.is_relative_to(path) for path in self.paths
        )


@dataclass(frozen=True)
class _FakeOptions:
    task: str
    working_directory: Path
    system_instructions: tuple[str, ...]
    model: str
    effort: ModelEffort
    available: tuple[_FileRule, ...]
    auto_approved: tuple[_FileRule, ...]
    disallowed: tuple[_FileRule, ...]


class _FakeSession:
    def __init__(self, options: _FakeOptions) -> None:
        self.options = options
        self._known_directories = frozenset(
            path
            for group in (options.available, options.auto_approved, options.disallowed)
            for rule in group
            for path in rule.directory_paths
        )
        self._closed = False

    def close(self) -> None:
        self._closed = True

    def blocking_reason(self, call: FakeToolUseBlock) -> str | None:
        if self._closed:
            raise RuntimeError("Fake session is closed")

        path = call.input.get("path") if call.input is not None else None
        if not isinstance(path, str) or not path.strip() or "\0" in path:
            return f"{call.tool_name} needs a usable file path"

        directory_spelling = _is_directory_spelling(path)
        options = self.options
        target = Path(normpath(options.working_directory / path))
        if (
            directory_spelling
            or options.working_directory.is_relative_to(target)
            or any(
                directory.is_relative_to(target)
                for directory in self._known_directories
            )
        ):
            return f"{call.tool_name} needs a usable file path, got a directory at {path!r}"
        if any(rule.matches(call.tool_name, target) for rule in options.disallowed):
            return f"{call.tool_name} is explicitly denied at {path!r}"
        if not any(rule.matches(call.tool_name, target) for rule in options.available):
            return f"{call.tool_name} is unavailable at {path!r}"
        if call.tool_name != "read_file" and not any(
            rule.matches(call.tool_name, target) for rule in options.auto_approved
        ):
            return f"{call.tool_name} requires approval at {path!r}"
        return None


class FakeAdapter(ExecutionAdapter[_FakeToolBinding]):
    """Expand a fixed scenario through the fake mapper on each invocation."""

    def __init__(
        self,
        *,
        actions: list[FakeAction] | tuple[FakeAction, ...],
        result: ExecutionResult | None = None,
        disconnect_after: int | None = None,
        delay_seconds: float = 0.0,
    ) -> None:
        if not isinstance(cast(object, actions), (list, tuple)):
            raise TypeError("FakeAdapter.actions must be a list or tuple of FakeAction")
        self._actions = tuple(actions)
        if not all(
            isinstance(cast(object, action), FakeAction) for action in self._actions
        ):
            raise TypeError("FakeAdapter.actions must contain only FakeAction values")
        if result is not None and not isinstance(cast(object, result), ExecutionResult):
            raise TypeError("FakeAdapter.result must be an ExecutionResult or None")
        if disconnect_after is not None:
            if isinstance(disconnect_after, bool) or not isinstance(
                cast(object, disconnect_after), int
            ):
                raise TypeError(
                    "FakeAdapter.disconnect_after must be an integer or None"
                )
            if not 1 <= disconnect_after <= len(self._actions):
                raise ValueError(
                    "FakeAdapter.disconnect_after must index a planned action"
                )
        if isinstance(delay_seconds, bool) or not isinstance(
            cast(object, delay_seconds), (int, float)
        ):
            raise TypeError("FakeAdapter.delay_seconds must be a number")
        # Validate the timer's float range without converting unbounded integers.
        if not 0 <= delay_seconds <= float_info.max:
            raise ValueError("FakeAdapter.delay_seconds must be finite and nonnegative")
        self._result = result
        self._disconnect_after = disconnect_after
        self._delay_seconds = delay_seconds
        self._mapper = FakeEventMapper()

    def resolve_tool(self, request: ToolRequest) -> _FakeToolBinding:
        if request.tool_id not in _FILE_TOOLS:
            raise ToolResolutionError(
                f"FakeAdapter cannot resolve {request!r}: unknown tool"
            )
        if any("\0" in scope for scope in request.values or ()):
            raise ToolResolutionError(
                f"FakeAdapter cannot resolve {request!r}: file scope contains a NUL character"
            )
        return _FakeToolBinding(request.tool_id, request.values)

    def _prepare(self, request: ExecutionRequest, directory: Path) -> _FakeOptions:
        def prepare_group(
            declarations: tuple[ToolRequest, ...],
        ) -> tuple[_FileRule, ...]:
            rules: list[_FileRule] = []
            for declaration in declarations:
                binding = self.resolve_tool(declaration)
                paths: list[Path] = []
                directory_paths: list[Path] = []
                for scope in binding.scopes or ():
                    directory_spelling = _is_directory_spelling(scope)
                    path = Path(normpath(directory / scope))
                    paths.append(path)
                    if directory_spelling:
                        directory_paths.append(path)
                rules.append(
                    _FileRule(
                        binding.tool_id,
                        tuple(paths) or (directory,),
                        tuple(directory_paths),
                    )
                )
            return tuple(rules)

        settings = request.settings
        available = (
            tuple(_FileRule(tool, (directory,)) for tool in _FILE_TOOLS)
            if settings.tools.available is None
            else prepare_group(settings.tools.available)
        )
        auto_approved = prepare_group(settings.permissions.auto_approved)
        disallowed = prepare_group(settings.permissions.disallowed)

        model = _MODEL_NAMES.get(settings.model.tier)
        effort = settings.model.effort
        if model is None or effort not in _MODEL_EFFORTS.get(model, ()):
            raise ValueError(
                f"FakeAdapter cannot select {settings.model.tier.value} tier "
                f"with {effort.value} effort"
            )

        instructions = _SYSTEM_INSTRUCTIONS
        if settings.system.additional_instructions is not None:
            instructions += (settings.system.additional_instructions,)
        return _FakeOptions(
            request.task,
            directory,
            instructions,
            model,
            effort,
            available,
            auto_approved,
            disallowed,
        )

    async def _start_session(self, options: _FakeOptions) -> _FakeSession:
        return _FakeSession(options)

    async def _deliver(self, message: FakeMessage, on_event: EventHandler) -> None:
        for event in self._mapper.map(message):
            await on_event(event)

    async def _run_actions(
        self, session: _FakeSession, on_event: EventHandler
    ) -> ExecutionResult:
        await self._deliver(FakeMetadata("session_started"), on_event)
        first_block = (FakeTextBlock("text-1", "Starting the scripted actions."),)
        blocked_reason = None

        for position, action in enumerate(self._actions, start=1):
            call_id = f"call-{position}"
            use = action._tool_use(call_id)  # pyright: ignore[reportPrivateUsage]
            blocks = (*first_block, use) if position == 1 else (use,)
            await self._deliver(FakeAssistantMessage(blocks), on_event)
            if self._delay_seconds > 0:
                await sleep(self._delay_seconds)

            reason = session.blocking_reason(use)
            if reason is None:
                output = action._successful_output()  # pyright: ignore[reportPrivateUsage]
                outcome = FakeOutcome.SUCCESS
            else:
                blocked_reason = blocked_reason or reason
                output = reason
                outcome = FakeOutcome.FAILURE
            await self._deliver(FakeToolResult(output, outcome, call_id), on_event)
            if position == self._disconnect_after:
                raise ConnectionError(
                    f"Fake session disconnected after {position} actions"
                )

        if self._result is not None:
            return self._result
        if blocked_reason is not None:
            return ExecutionResult(ExecutionStatus.FAILED, error=blocked_reason)
        return ExecutionResult(ExecutionStatus.COMPLETED)

    async def run(
        self, request: ExecutionRequest, *, on_event: EventHandler
    ) -> ExecutionResult:
        working_directory = request.settings.system.working_directory
        if working_directory is not None and "\0" in working_directory:
            raise ValueError(
                f"FakeAdapter working directory {working_directory!r} contains a NUL character"
            )
        directory = Path(abspath(working_directory or "."))
        session = await self._start_session(self._prepare(request, directory))
        try:
            result = await self._run_actions(session, on_event)
        except BaseException as primary:
            try:
                session.close()
            except BaseException as secondary:
                diagnostic = "".join(format_exception(secondary, chain=False)).rstrip()
                primary.add_note(f"Fake session cleanup failed:\n{diagnostic}")
            raise
        session.close()
        return result
