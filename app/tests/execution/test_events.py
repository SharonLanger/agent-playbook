"""Validation, identity and immutable payloads for the five shared events."""

import asyncio
import json
import operator
import re
from collections.abc import Callable, Mapping
from dataclasses import FrozenInstanceError
from types import MappingProxyType
from typing import cast

import pytest

from agent_playbook.agents.agent import Agent
from agent_playbook.execution.events import (
    AgentEvent,
    ExecutionFinished,
    ExecutionStarted,
    FrozenJsonValue,
    JsonValue,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
    to_json_value,
)
from agent_playbook.execution.result import ExecutionResult, ExecutionStatus


class RecordingRole(Agent):
    def __init__(self) -> None:
        self.observed: list[object] = []

    async def handle_event(self, event: AgentEvent) -> None:
        match event:
            case ExecutionStarted():
                self.observed.append(event.type)
            case TextProduced(text_id, text):
                self.observed.append((text_id, text))
            case ToolCallObserved(tool_name=tool_name):
                self.observed.append(tool_name)
            case ToolResultObserved(tool_call_id=None, status=ToolStatus.SUCCEEDED):
                self.observed.append(("result without call ID", event.status))
            case ToolResultObserved(tool_call_id=tool_call_id, status=status):
                self.observed.append((tool_call_id, status))
            case ExecutionFinished(result):
                self.observed.append(result)


def test_t03_fixed_tags_and_union_consumed_by_role() -> None:
    result = ExecutionResult(ExecutionStatus.COMPLETED, final_text="")
    finished = ExecutionFinished(result)
    events: list[AgentEvent] = [
        ExecutionStarted(),
        TextProduced("unit", ""),
        ToolCallObserved(None, "Read", {"path": "docs"}),
        ToolResultObserved(None, ["contents"], ToolStatus.SUCCEEDED),
        finished,
    ]
    assert [event.type for event in events] == [
        "execution_started",
        "text_produced",
        "tool_call_observed",
        "tool_result_observed",
        "execution_finished",
    ]
    role = RecordingRole()

    async def observe() -> None:
        for event in events:
            await role.handle_event(event)

    asyncio.run(observe())
    assert role.observed == [
        "execution_started",
        ("unit", ""),
        "Read",
        ("result without call ID", ToolStatus.SUCCEEDED),
        result,
    ]
    assert role.observed[-1] is finished.result is result


@pytest.mark.parametrize(
    ("constructor", "args", "tag"),
    [
        (ExecutionStarted, (), "execution_started"),
        (TextProduced, ("unit", ""), "text_produced"),
        (ToolCallObserved, (None, "Read"), "tool_call_observed"),
        (ToolResultObserved, (None, None, ToolStatus.UNKNOWN), "tool_result_observed"),
        (
            ExecutionFinished,
            (ExecutionResult(ExecutionStatus.FAILED),),
            "execution_finished",
        ),
    ],
)
def test_t03_tag_cannot_be_supplied_to_any_constructor(
    constructor: Callable[..., AgentEvent], args: tuple[object, ...], tag: str
) -> None:
    with pytest.raises(TypeError, match="type"):
        constructor(*args, type=tag)


@pytest.mark.parametrize("identity", ["007", " 7 "])
def test_t04_exact_event_ids_survive_construction(identity: str) -> None:
    assert TextProduced(identity, "").text_id == identity
    assert ToolCallObserved(identity, "Read").tool_call_id == identity
    assert (
        ToolResultObserved(identity, None, ToolStatus.UNKNOWN).tool_call_id == identity
    )


_ID_CONSTRUCTORS: tuple[tuple[Callable[[str], AgentEvent], str], ...] = (
    (lambda identity: TextProduced(identity, ""), "TextProduced.text_id"),
    (
        lambda identity: ToolCallObserved(identity, "Read"),
        "ToolCallObserved.tool_call_id",
    ),
    (
        lambda identity: ToolResultObserved(identity, None, ToolStatus.UNKNOWN),
        "ToolResultObserved.tool_call_id",
    ),
)


@pytest.mark.parametrize(("constructor", "field"), _ID_CONSTRUCTORS)
def test_t04_t05_invalid_ids_raise_at_construction(
    constructor: Callable[[str], AgentEvent], field: str
) -> None:
    for blank in ("", " \t\n", "\u2003"):
        with pytest.raises(ValueError) as error:
            constructor(blank)
        assert all(fragment in str(error.value) for fragment in (field, "nonblank"))

    with pytest.raises(TypeError) as error:
        constructor(cast(str, 7))
    assert all(fragment in str(error.value) for fragment in (field, "string"))


def test_t04_t15_missing_ids_and_unknown_status_are_independent() -> None:
    with pytest.raises(TypeError, match="TextProduced.text_id.*string"):
        TextProduced(cast(str, None), "")

    call = ToolCallObserved("reported-call", "Read")
    unidentified_call = ToolCallObserved(None, "Read")
    assert unidentified_call.tool_call_id is None
    assert unidentified_call.input is None
    finished_without_id = ToolResultObserved(None, "", ToolStatus.SUCCEEDED)
    known_id_without_status = ToolResultObserved(
        "reported-call", None, ToolStatus.UNKNOWN
    )
    assert finished_without_id.tool_call_id is None
    assert finished_without_id.status is ToolStatus.SUCCEEDED
    assert finished_without_id.output == ""
    assert known_id_without_status.tool_call_id == call.tool_call_id
    assert known_id_without_status.output is None
    assert known_id_without_status.status is ToolStatus.UNKNOWN
    assert (
        TextProduced("local", "first").text_id == TextProduced("local", "again").text_id
    )


def test_t03_t15_exact_tool_status_members() -> None:
    assert {name: status.value for name, status in ToolStatus.__members__.items()} == {
        "SUCCEEDED": "succeeded",
        "FAILED": "failed",
        "UNKNOWN": "unknown",
    }


@pytest.mark.parametrize(
    ("status", "spelling"),
    [
        (ToolStatus.SUCCEEDED, "succeeded"),
        (ToolStatus.FAILED, "failed"),
        (ToolStatus.UNKNOWN, "unknown"),
    ],
)
def test_t03_t15_tool_status_vocabulary(status: ToolStatus, spelling: str) -> None:
    assert status.value == spelling
    event = ToolResultObserved(None, None, status)
    assert event.status is status
    assert event.tool_call_id is None


def test_t05_event_field_types_and_free_text() -> None:
    assert ToolCallObserved(None, "", {}).tool_name == ""
    assert ToolCallObserved(None, "Read", {}).input == {}
    assert TextProduced("text", " \n ").text == " \n "

    with pytest.raises(TypeError, match="ToolCallObserved.tool_name.*string"):
        ToolCallObserved(None, cast(str, 5))
    with pytest.raises(TypeError, match="ToolCallObserved.input.*JSON object"):
        ToolCallObserved(None, "Read", cast("dict[str, JsonValue]", []))
    with pytest.raises(TypeError, match="ToolCallObserved.input.*JSON object"):
        ToolCallObserved(
            None, "Read", cast("dict[str, JsonValue]", MappingProxyType({}))
        )
    with pytest.raises(TypeError, match="ToolResultObserved.status.*ToolStatus"):
        ToolResultObserved(None, None, cast(ToolStatus, "unknown"))
    with pytest.raises(TypeError, match="ExecutionFinished.result.*ExecutionResult"):
        ExecutionFinished(cast(ExecutionResult, None))


@pytest.mark.parametrize(
    ("construct", "exception", "diagnostic"),
    [
        (
            lambda: TextProduced("valid-id", cast(str, 42)),
            TypeError,
            ("TextProduced", "text", "string"),
        ),
        (
            lambda: TextProduced(" ", ""),
            ValueError,
            ("TextProduced", "text_id", "nonblank"),
        ),
    ],
)
def test_t08_invalid_creation_propagates_without_returning_a_substitute(
    construct: Callable[[], AgentEvent],
    exception: type[Exception],
    diagnostic: tuple[str, ...],
) -> None:
    returned: list[AgentEvent] = []

    def construct_then_continue() -> None:
        event = construct()
        returned.append(event)

    with pytest.raises(exception) as error:
        construct_then_continue()

    assert returned == []
    assert set(diagnostic) <= set(re.findall(r"\w+", str(error.value)))


def test_t05_multiple_invalid_fields_report_one_correct_error() -> None:
    with pytest.raises((TypeError, ValueError)) as error:
        TextProduced(" ", cast(str, 42))

    words = set(re.findall(r"\w+", str(error.value)))
    routes = (
        (ValueError, "text_id", "nonblank"),
        (TypeError, "text", "string"),
    )
    assert "TextProduced" in words
    assert any(
        isinstance(error.value, exception) and {field, rule} <= words
        for exception, field, rule in routes
    )


@pytest.mark.parametrize("is_output", [False, True], ids=["tool-input", "tool-output"])
def test_t09_invalid_json_is_rejected_inside_valid_containers(is_output: bool) -> None:
    def construct(payload: dict[str, JsonValue]) -> FrozenJsonValue:
        if is_output:
            return ToolResultObserved(None, payload, ToolStatus.UNKNOWN).output
        return ToolCallObserved(None, "Read", payload).input

    with pytest.raises(TypeError) as error:
        construct({"files": [cast(JsonValue, object())]})

    model = "ToolResultObserved.output" if is_output else "ToolCallObserved.input"
    assert all(
        part in str(error.value) for part in (model, "files", "[0]", "JSON value")
    )

    payload: dict[str, JsonValue] = {"files": [{"path": "docs"}, None]}
    assert to_json_value(construct(payload)) == payload


def test_t10_t14_original_containers_and_export_cannot_alter_snapshots() -> None:
    details: dict[str, JsonValue] = {"path": "docs/README.md"}
    items: list[JsonValue] = [details, None, False, 1, 2.5, "last"]
    original: dict[str, JsonValue] = {"files": items, "repeat": items}
    expected_items: list[JsonValue] = [
        {"path": "docs/README.md"},
        None,
        False,
        1,
        2.5,
        "last",
    ]
    expected: dict[str, JsonValue] = {"files": expected_items, "repeat": expected_items}
    call = ToolCallObserved("call", "Read", original)
    result = ToolResultObserved("call", original, ToolStatus.SUCCEEDED)

    details["path"] = "changed"
    items.reverse()
    items.append("new")
    del original["files"]
    original["new"] = ["added"]

    for payload in (call.input, result.output):
        first = to_json_value(payload)
        assert isinstance(first, dict)
        assert first == expected
        assert first["files"] == [
            {"path": "docs/README.md"},
            None,
            False,
            1,
            2.5,
            "last",
        ]
        exported_items = first["files"]
        assert isinstance(exported_items, list)
        assert exported_items[2] is False
        assert type(exported_items[3]) is int
        assert type(exported_items[4]) is float
        assert json.loads(json.dumps(first)) == first
        exported_details = exported_items[0]
        assert isinstance(exported_details, dict)
        exported_details.clear()
        exported_items.reverse()
        del first["repeat"]
        assert to_json_value(payload) == expected


def test_t11_nested_mutation_and_outer_field_assignment_are_rejected() -> None:
    original: dict[str, JsonValue] = {"files": [{"path": "docs"}, None]}
    call = ToolCallObserved("call", "Read", original)
    returned = ExecutionResult(ExecutionStatus.COMPLETED)
    finished = ExecutionFinished(returned)
    result = ToolResultObserved("call", original, ToolStatus.SUCCEEDED)
    for event, field, value in (
        (ExecutionStarted(), "type", "start"),
        (TextProduced("text", "original"), "text", "changed"),
        (call, "input", None),
        (result, "output", None),
        (finished, "result", None),
        (finished.result, "status", ExecutionStatus.CANCELLED),
    ):
        with pytest.raises(FrozenInstanceError):
            setattr(event, field, value)

    for snapshot in (call.input, result.output):
        assert isinstance(snapshot, Mapping)
        runtime_root = cast("dict[str, FrozenJsonValue]", snapshot)
        with pytest.raises(TypeError):
            operator.setitem(runtime_root, "new", "value")
        with pytest.raises(TypeError):
            operator.setitem(runtime_root, "files", "changed")
        with pytest.raises(TypeError):
            operator.delitem(runtime_root, "files")

        files = snapshot["files"]
        assert isinstance(files, tuple)
        nested = files[0]
        assert isinstance(nested, Mapping)
        runtime_mapping = cast("dict[str, FrozenJsonValue]", nested)
        runtime_array = cast("list[FrozenJsonValue]", files)
        with pytest.raises(TypeError):
            operator.setitem(runtime_mapping, "new", "value")
        with pytest.raises(TypeError):
            operator.setitem(runtime_mapping, "path", "changed")
        with pytest.raises(TypeError):
            operator.delitem(runtime_mapping, "path")
        with pytest.raises(AttributeError):
            runtime_array.append("extra")
        with pytest.raises(TypeError):
            operator.setitem(runtime_array, 0, "changed")
        with pytest.raises(TypeError):
            operator.delitem(runtime_array, 0)
        assert to_json_value(snapshot) == original

    assert finished.result is returned
    assert returned.status is ExecutionStatus.COMPLETED


@pytest.mark.parametrize("is_output", [False, True], ids=["tool-input", "tool-output"])
def test_t14_nested_tuples_fail_but_lists_are_accepted(is_output: bool) -> None:
    def construct(payload: dict[str, JsonValue]) -> FrozenJsonValue:
        if is_output:
            return ToolResultObserved(None, payload, ToolStatus.UNKNOWN).output
        return ToolCallObserved(None, "Read", payload).input

    with pytest.raises(TypeError, match="files.*JSON value"):
        construct({"files": cast(JsonValue, ("a.md", "b.md"))})

    payload: dict[str, JsonValue] = {"files": ["a.md", "b.md"]}
    assert to_json_value(construct(payload)) == payload


def test_t14_top_level_tool_output_accepts_lists_and_rejects_tuples() -> None:
    with pytest.raises(TypeError, match="ToolResultObserved.output.*JSON value"):
        ToolResultObserved(None, cast(JsonValue, ("a", "b")), ToolStatus.UNKNOWN)
    event = ToolResultObserved(None, ["a", "b"], ToolStatus.UNKNOWN)
    assert event.output == ("a", "b")
    assert to_json_value(event.output) == ["a", "b"]


@pytest.mark.parametrize(
    ("value", "exception", "reason"),
    [
        ({2: "value"}, TypeError, "key.*string"),
        (float("nan"), ValueError, "finite"),
        (float("inf"), ValueError, "finite"),
        (float("-inf"), ValueError, "finite"),
        (object(), TypeError, "JSON value"),
    ],
)
def test_t14_rejects_json_invalid_keys_numbers_and_objects(
    value: object, exception: type[Exception], reason: str
) -> None:
    payload: dict[str, JsonValue] = {"data": [cast(JsonValue, value)]}
    with pytest.raises(exception, match=f"ToolCallObserved.input.*data.*{reason}"):
        ToolCallObserved(None, "Read", payload)
    with pytest.raises(exception, match=f"ToolResultObserved.output.*data.*{reason}"):
        ToolResultObserved(None, payload, ToolStatus.UNKNOWN)


class IntWithMetadata(int):
    metadata: list[str]


class FloatWithMetadata(float):
    metadata: list[str]


class StrWithMetadata(str):
    metadata: list[str]


@pytest.mark.parametrize(
    "scalar", [IntWithMetadata(7), FloatWithMetadata(2.5), StrWithMetadata("docs")]
)
def test_t09_t14_rejects_nonplain_json_scalars(
    scalar: IntWithMetadata | FloatWithMetadata | StrWithMetadata,
) -> None:
    scalar.metadata = []
    payload: dict[str, JsonValue] = {"files": [scalar]}
    with pytest.raises(
        TypeError, match=r"ToolCallObserved.input.*files.*\[0\].*JSON value"
    ):
        ToolCallObserved(None, "Read", payload)
    with pytest.raises(
        TypeError, match=r"ToolResultObserved.output.*files.*\[0\].*JSON value"
    ):
        ToolResultObserved(None, payload, ToolStatus.UNKNOWN)


def test_t09_t14_rejects_nonplain_json_object_keys() -> None:
    key = StrWithMetadata("path")
    key.metadata = []
    payload: dict[str, JsonValue] = {"files": [{key: "docs"}]}
    with pytest.raises(
        TypeError, match=r"ToolCallObserved.input.*files.*\[0\].*key.*index 0.*string"
    ):
        ToolCallObserved(None, "Read", payload)
    with pytest.raises(
        TypeError,
        match=r"ToolResultObserved.output.*files.*\[0\].*key.*index 0.*string",
    ):
        ToolResultObserved(None, payload, ToolStatus.UNKNOWN)


def test_t14_rejects_cycles_through_objects_and_arrays() -> None:
    nested: list[JsonValue] = []
    root: dict[str, JsonValue] = {"entries": nested}
    nested.append(root)

    with pytest.raises(
        ValueError, match=r"ToolCallObserved.input.*entries.*\[0\].*cycle"
    ):
        ToolCallObserved(None, "Read", root)
    with pytest.raises(
        ValueError, match=r"ToolResultObserved.output.*\[0\].*entries.*cycle"
    ):
        ToolResultObserved(None, nested, ToolStatus.UNKNOWN)


@pytest.mark.parametrize("is_output", [False, True], ids=["tool-input", "tool-output"])
def test_t10_t14_deep_json_arrays_round_trip_without_recursion(is_output: bool) -> None:
    depth = 600
    encoded = "[" * depth + "0" + "]" * depth
    array = cast("list[JsonValue]", json.loads(encoded))
    snapshot: FrozenJsonValue
    if is_output:
        snapshot = ToolResultObserved(None, array, ToolStatus.SUCCEEDED).output
        assert json.dumps(to_json_value(snapshot)) == encoded
    else:
        payload: dict[str, JsonValue] = {"tree": array}
        frozen = ToolCallObserved(None, "Read", payload).input
        assert frozen is not None
        assert json.dumps(to_json_value(frozen)) == json.dumps(payload)
        snapshot = frozen["tree"]

    for _ in range(depth):
        assert isinstance(snapshot, tuple)
        assert len(snapshot) == 1
        snapshot = snapshot[0]
    assert type(snapshot) is int and snapshot == 0


@pytest.mark.parametrize("is_output", [False, True], ids=["tool-input", "tool-output"])
def test_t14_rejects_deep_json_cycles_with_the_payload_path(is_output: bool) -> None:
    depth = 600
    root: list[JsonValue] = []
    tail = root
    for _ in range(depth - 1):
        child: list[JsonValue] = []
        tail.append(child)
        tail = child
    tail.append(root)

    with pytest.raises(ValueError) as error:
        if is_output:
            ToolResultObserved(None, root, ToolStatus.UNKNOWN)
        else:
            ToolCallObserved(None, "Read", {"tree": root})

    field = (
        "ToolResultObserved.output" if is_output else "ToolCallObserved.input['tree']"
    )
    message = str(error.value)
    assert field + "[0]" * depth in message
    assert "cycle" in message
