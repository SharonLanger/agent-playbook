"""Shared execution events and immutable snapshots of their JSON payloads."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from math import isfinite
from types import MappingProxyType
from typing import Literal, cast

from agent_playbook.execution.result import ExecutionResult

type _JsonScalar = None | bool | int | float | str
type JsonValue = _JsonScalar | list[JsonValue] | dict[str, JsonValue]
type FrozenJsonValue = (
    _JsonScalar | tuple[FrozenJsonValue, ...] | Mapping[str, FrozenJsonValue]
)


class ToolStatus(StrEnum):
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ExecutionStarted:
    type: Literal["execution_started"] = field(default="execution_started", init=False)


@dataclass(frozen=True)
class TextProduced:
    text_id: str
    text: str
    type: Literal["text_produced"] = field(default="text_produced", init=False)

    def __post_init__(self) -> None:
        _validate_id(self.text_id, "TextProduced.text_id")
        if not isinstance(cast(object, self.text), str):
            raise TypeError("TextProduced.text must be a string")


@dataclass(frozen=True, init=False)
class ToolCallObserved:
    tool_call_id: str | None
    tool_name: str
    input: Mapping[str, FrozenJsonValue] | None
    type: Literal["tool_call_observed"] = field(
        default="tool_call_observed", init=False
    )

    def __init__(
        self,
        tool_call_id: str | None,
        tool_name: str,
        input: dict[str, JsonValue] | None = None,
    ) -> None:
        _validate_id(tool_call_id, "ToolCallObserved.tool_call_id", allow_none=True)
        if not isinstance(cast(object, tool_name), str):
            raise TypeError("ToolCallObserved.tool_name must be a string")

        snapshot = None
        if input is not None:
            if not isinstance(cast(object, input), dict):
                raise TypeError(
                    "ToolCallObserved.input must be a JSON object (dict) or None"
                )
            snapshot = cast(
                "Mapping[str, FrozenJsonValue]",
                _freeze_json(input, "ToolCallObserved.input", set()),
            )

        object.__setattr__(self, "tool_call_id", tool_call_id)
        object.__setattr__(self, "tool_name", tool_name)
        object.__setattr__(self, "input", snapshot)


@dataclass(frozen=True, init=False)
class ToolResultObserved:
    tool_call_id: str | None
    output: FrozenJsonValue
    status: ToolStatus
    type: Literal["tool_result_observed"] = field(
        default="tool_result_observed", init=False
    )

    def __init__(
        self, tool_call_id: str | None, output: JsonValue, status: ToolStatus
    ) -> None:
        _validate_id(tool_call_id, "ToolResultObserved.tool_call_id", allow_none=True)
        if not isinstance(cast(object, status), ToolStatus):
            raise TypeError("ToolResultObserved.status must be a ToolStatus")
        snapshot = _freeze_json(output, "ToolResultObserved.output", set())

        object.__setattr__(self, "tool_call_id", tool_call_id)
        object.__setattr__(self, "output", snapshot)
        object.__setattr__(self, "status", status)


@dataclass(frozen=True)
class ExecutionFinished:
    result: ExecutionResult
    type: Literal["execution_finished"] = field(
        default="execution_finished", init=False
    )

    def __post_init__(self) -> None:
        if not isinstance(cast(object, self.result), ExecutionResult):
            raise TypeError("ExecutionFinished.result must be an ExecutionResult")


type AgentEvent = (
    ExecutionStarted
    | TextProduced
    | ToolCallObserved
    | ToolResultObserved
    | ExecutionFinished
)


def _validate_id(value: object, field: str, *, allow_none: bool = False) -> None:
    if value is None and allow_none:
        return
    if not isinstance(value, str):
        expected = "a string or None" if allow_none else "a string"
        raise TypeError(f"{field} must be {expected}")
    if not value.strip():
        raise ValueError(f"{field} must be nonblank")


def _freeze_json(value: object, path: str, ancestors: set[int]) -> FrozenJsonValue:
    # Scalar subclasses can attach mutable state that would escape the snapshot.
    if value is None or type(value) is bool or type(value) is int or type(value) is str:
        return value
    if type(value) is float:
        if not isfinite(value):
            raise ValueError(f"{path} must be a finite JSON number")
        return value
    if not isinstance(value, (dict, list)):
        raise TypeError(
            f"{path} must be a JSON value (None, plain bool, int, float, str, dict, or list)"
        )

    identity = id(cast(object, value))
    if identity in ancestors:
        raise ValueError(f"{path} contains a cycle in the JSON payload")
    ancestors.add(identity)
    try:
        if isinstance(value, list):
            return tuple(
                _freeze_json(item, f"{path}[{index}]", ancestors)
                for index, item in enumerate(cast("list[object]", value))
            )
        snapshot: dict[str, FrozenJsonValue] = {}
        items = cast("dict[object, object]", value).items()
        for index, (key, item) in enumerate(items):
            if type(key) is not str:
                raise TypeError(f"{path} key at index {index} must be a plain string")
            snapshot[key] = _freeze_json(item, f"{path}[{key!r}]", ancestors)
        return MappingProxyType(snapshot)
    finally:
        ancestors.remove(identity)


def to_json_value(value: FrozenJsonValue) -> JsonValue:
    """Export a validated payload as fresh containers suitable for JSON."""
    if isinstance(value, Mapping):
        return {key: to_json_value(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [to_json_value(item) for item in value]
    return value
