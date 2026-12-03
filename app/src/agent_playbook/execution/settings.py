"""Provider-independent settings for one execution."""

from dataclasses import dataclass, field
from typing import cast

from agent_playbook.execution.model_settings import ModelSettings
from agent_playbook.execution.permissions import PermissionSettings
from agent_playbook.execution.system_settings import SystemSettings
from agent_playbook.execution.tool_settings import ToolSettings


@dataclass(frozen=True)
class ExecutionSettings:
    model: ModelSettings = field(default_factory=ModelSettings)
    system: SystemSettings = field(default_factory=SystemSettings)
    tools: ToolSettings = field(default_factory=ToolSettings)
    permissions: PermissionSettings = field(default_factory=PermissionSettings)

    def __post_init__(self) -> None:
        if not isinstance(cast(object, self.model), ModelSettings):
            raise TypeError("ExecutionSettings.model must be a ModelSettings")
        if not isinstance(cast(object, self.system), SystemSettings):
            raise TypeError("ExecutionSettings.system must be a SystemSettings")
        if not isinstance(cast(object, self.tools), ToolSettings):
            raise TypeError("ExecutionSettings.tools must be a ToolSettings")
        if not isinstance(cast(object, self.permissions), PermissionSettings):
            raise TypeError(
                "ExecutionSettings.permissions must be a PermissionSettings"
            )
