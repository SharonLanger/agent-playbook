"""Standalone, immutable configuration for an agent invocation."""

from collections.abc import Callable
from dataclasses import FrozenInstanceError
from typing import cast

import pytest

from agent_playbook.execution.model_settings import (
    ModelEffort,
    ModelSettings,
    ModelTier,
)
from agent_playbook.execution.permissions import PermissionSettings
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.settings import ExecutionSettings
from agent_playbook.execution.system_settings import SystemSettings
from agent_playbook.execution.tool_settings import ToolRequest, ToolSettings


def test_t12_task_only_request_constructs_fresh_defaults() -> None:
    request = ExecutionRequest("  Review the design.\n")
    other = ExecutionRequest("Another task")
    defaults = request.settings
    assert request.task == "  Review the design.\n"
    assert defaults.model.tier is ModelTier.MEDIUM
    assert defaults.model.effort is ModelEffort.MEDIUM
    assert defaults.system.working_directory is None
    assert defaults.system.additional_instructions is None
    assert defaults.tools.available is None
    assert defaults.permissions.auto_approved == ()
    assert defaults.permissions.disallowed == ()

    assert defaults == other.settings
    assert defaults is not other.settings
    assert defaults.model is not other.settings.model
    assert defaults.system is not other.settings.system
    assert defaults.tools is not other.settings.tools
    assert defaults.permissions is not other.settings.permissions


def test_t12_model_and_effort_are_independent() -> None:
    assert {tier.value for tier in ModelTier} == {"low", "medium", "high"}
    assert {effort.value for effort in ModelEffort} == {"low", "medium", "high"}
    model = ModelSettings(ModelTier.LOW, ModelEffort.HIGH)
    assert model.tier is ModelTier.LOW
    assert model.effort is ModelEffort.HIGH
    assert ModelSettings(effort=ModelEffort.HIGH).tier is ModelTier.MEDIUM


def test_t06_t13_distinct_default_empty_and_explicit_available_tools() -> None:
    configured = ToolRequest("read_file", ("README.md", "docs"))
    default = ExecutionRequest("Review with provider defaults")
    zero = ExecutionRequest("Use no tools", ExecutionSettings(tools=ToolSettings(())))
    explicit = ExecutionRequest(
        "Use one tool", ExecutionSettings(tools=ToolSettings((configured,)))
    )

    assert default.settings.tools.available is None
    assert zero.settings.tools.available == ()
    assert explicit.settings.tools.available == (configured,)
    assert zero.settings.permissions.auto_approved == ()
    assert zero.settings.permissions.disallowed == ()


@pytest.mark.parametrize("tool_id", ["read_file", "write_file", "edit_file"])
def test_t13_file_scopes_keep_each_form_in_all_three_collections(tool_id: str) -> None:
    entries = (
        ToolRequest(tool_id),
        ToolRequest(tool_id, None),
        ToolRequest(tool_id, ()),
        ToolRequest(tool_id, ("src/report.py", "src")),
    )
    settings = ExecutionSettings(
        tools=ToolSettings(available=entries),
        permissions=PermissionSettings(auto_approved=entries, disallowed=entries),
    )

    expected = (
        (tool_id, None),
        (tool_id, None),
        (tool_id, ()),
        (tool_id, ("src/report.py", "src")),
    )
    for group in (
        settings.tools.available,
        settings.permissions.auto_approved,
        settings.permissions.disallowed,
    ):
        assert group is not None
        assert all(type(entry) is ToolRequest for entry in group)
        assert tuple((entry.tool_id, entry.values) for entry in group) == expected
    assert PermissionSettings().disallowed == ()


def test_t13_t14_t17_reused_settings_keep_scopes_and_are_frozen() -> None:
    allowed = ToolRequest("edit_file", ("src", "src/manual.txt", "src"))
    denied = ToolRequest("edit_file", ("src/generated",))
    system = SystemSettings(" ./project ", "  Review this change. \n")
    settings = ExecutionSettings(
        system=system,
        tools=ToolSettings((allowed,)),
        permissions=PermissionSettings(auto_approved=(allowed,), disallowed=(denied,)),
    )
    first = ExecutionRequest("Review one proposal", settings)
    second = ExecutionRequest("Review another proposal", settings)
    conflicting = ExecutionSettings(
        tools=ToolSettings((allowed,)),
        permissions=PermissionSettings(auto_approved=(denied,), disallowed=(allowed,)),
    )

    assert first.settings is second.settings is settings
    assert system.working_directory == " ./project "
    assert system.additional_instructions == "  Review this change. \n"
    assert settings.tools.available == settings.permissions.auto_approved == (allowed,)
    assert settings.permissions.disallowed == (denied,)
    assert allowed.values == ("src", "src/manual.txt", "src")
    assert denied.values == ("src/generated",)
    assert conflicting.permissions.disallowed == (allowed,)
    assert conflicting.permissions.auto_approved == (denied,)

    for model, field in (
        (first, "task"),
        (settings, "tools"),
        (settings.model, "tier"),
        (system, "working_directory"),
        (settings.tools, "available"),
        (settings.permissions, "disallowed"),
        (allowed, "values"),
        (allowed, "tool_id"),
    ):
        with pytest.raises(FrozenInstanceError):
            setattr(model, field, None)
    assert allowed.values == ("src", "src/manual.txt", "src")
    assert first.settings.permissions.disallowed == (denied,)


def test_t17_general_tool_ids_and_values_remain_extensible() -> None:
    assert ToolRequest("read_file").values is None
    assert ToolRequest("future_tool", ("", " \t ")).values == ("", " \t ")
    assert ToolRequest(" unusual_id ").tool_id == " unusual_id "
    assert ToolRequest("delete_file").tool_id == "delete_file"


def test_t19_whole_file_write_scope_survives_configuration() -> None:
    permitted = ToolRequest("write_file", ("src",))
    denied = ToolRequest("write_file", ("src/generated",))
    request = ExecutionRequest(
        "Write report.py",
        ExecutionSettings(
            tools=ToolSettings(available=(permitted,)),
            permissions=PermissionSettings(disallowed=(denied,)),
        ),
    )
    available = request.settings.tools.available
    assert available is not None
    assert [(tool.tool_id, tool.values) for tool in available] == [
        ("write_file", ("src",)),
    ]
    assert [
        (tool.tool_id, tool.values) for tool in request.settings.permissions.disallowed
    ] == [("write_file", ("src/generated",))]


@pytest.mark.parametrize(
    ("construct", "diagnostic"),
    [
        (lambda: ExecutionRequest(" \t "), ("ExecutionRequest.task", "nonblank")),
        (
            lambda: SystemSettings(working_directory=" \n "),
            ("SystemSettings.working_directory", "nonblank"),
        ),
        (lambda: ToolRequest(" "), ("ToolRequest.tool_id", "nonblank")),
        (
            lambda: ToolRequest("read_file", ("docs", " ")),
            ("ToolRequest.values", "[1]", "nonblank path"),
        ),
        (
            lambda: ToolRequest("write_file", (" ",)),
            ("ToolRequest.values", "[0]", "nonblank path"),
        ),
        (
            lambda: ToolRequest("edit_file", (" ",)),
            ("ToolRequest.values", "[0]", "nonblank path"),
        ),
    ],
)
def test_t05_t12_t17_blank_required_values(
    construct: Callable[[], object], diagnostic: tuple[str, ...]
) -> None:
    with pytest.raises(ValueError) as error:
        construct()
    assert all(part in str(error.value) for part in diagnostic)


@pytest.mark.parametrize(
    ("construct", "diagnostic"),
    [
        (lambda: ExecutionRequest(cast(str, 42)), ("ExecutionRequest.task", "string")),
        (
            lambda: ExecutionRequest("Review", cast(ExecutionSettings, None)),
            ("ExecutionRequest.settings", "ExecutionSettings"),
        ),
        (
            lambda: ExecutionSettings(model=cast(ModelSettings, None)),
            ("ExecutionSettings.model", "ModelSettings"),
        ),
        (
            lambda: ExecutionSettings(system=cast(SystemSettings, None)),
            ("ExecutionSettings.system", "SystemSettings"),
        ),
        (
            lambda: ExecutionSettings(tools=cast(ToolSettings, None)),
            ("ExecutionSettings.tools", "ToolSettings"),
        ),
        (
            lambda: ExecutionSettings(permissions=cast(PermissionSettings, None)),
            ("ExecutionSettings.permissions", "PermissionSettings"),
        ),
        (
            lambda: ModelSettings(cast(ModelTier, "medium")),
            ("ModelSettings.tier", "ModelTier"),
        ),
        (
            lambda: ModelSettings(effort=cast(ModelEffort, ModelTier.MEDIUM)),
            ("ModelSettings.effort", "ModelEffort"),
        ),
        (
            lambda: SystemSettings(cast(str, 4)),
            ("SystemSettings.working_directory", "string"),
        ),
        (
            lambda: SystemSettings(additional_instructions=cast(str, [])),
            ("SystemSettings.additional_instructions", "string"),
        ),
        (lambda: ToolRequest(cast(str, 7)), ("ToolRequest.tool_id", "string")),
        (
            lambda: ToolRequest("read_file", cast("tuple[str, ...]", ["docs"])),
            ("ToolRequest.values", "tuple"),
        ),
        (
            lambda: ToolRequest("read_file", ("docs", cast(str, 7))),
            ("ToolRequest.values", "[1]", "string"),
        ),
        (
            lambda: ToolSettings(cast("tuple[ToolRequest, ...]", [])),
            ("ToolSettings.available", "tuple"),
        ),
        (
            lambda: ToolSettings((cast(ToolRequest, "read_file"),)),
            ("ToolSettings.available", "[0]", "ToolRequest"),
        ),
        (
            lambda: PermissionSettings(
                auto_approved=cast("tuple[ToolRequest, ...]", None)
            ),
            ("PermissionSettings.auto_approved", "tuple"),
        ),
        (
            lambda: PermissionSettings(disallowed=cast("tuple[ToolRequest, ...]", [])),
            ("PermissionSettings.disallowed", "tuple"),
        ),
        (
            lambda: PermissionSettings(auto_approved=(cast(ToolRequest, "read_file"),)),
            ("PermissionSettings.auto_approved", "[0]", "ToolRequest"),
        ),
        (
            lambda: PermissionSettings(disallowed=(cast(ToolRequest, "read_file"),)),
            ("PermissionSettings.disallowed", "[0]", "ToolRequest"),
        ),
    ],
)
def test_t05_t12_t17_wrong_settings_field_types(
    construct: Callable[[], object], diagnostic: tuple[str, ...]
) -> None:
    with pytest.raises(TypeError) as error:
        construct()
    assert all(part in str(error.value) for part in diagnostic)
