"""Automatic approvals and explicit denials for one invocation."""

from dataclasses import dataclass

from agent_playbook.execution.tool_settings import ToolRequest, validate_tool_requests


@dataclass(frozen=True)
class PermissionSettings:
    auto_approved: tuple[ToolRequest, ...] = ()
    disallowed: tuple[ToolRequest, ...] = ()

    def __post_init__(self) -> None:
        validate_tool_requests(self.auto_approved, "PermissionSettings.auto_approved")
        validate_tool_requests(self.disallowed, "PermissionSettings.disallowed")
