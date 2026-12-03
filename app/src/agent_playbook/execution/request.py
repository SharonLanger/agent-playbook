"""The task and settings submitted for one agent invocation."""

from dataclasses import dataclass, field
from typing import cast

from agent_playbook.execution.settings import ExecutionSettings


@dataclass(frozen=True)
class ExecutionRequest:
    task: str
    settings: ExecutionSettings = field(default_factory=ExecutionSettings)

    def __post_init__(self) -> None:
        if not isinstance(cast(object, self.task), str):
            raise TypeError("ExecutionRequest.task must be a string")
        if not self.task.strip():
            raise ValueError("ExecutionRequest.task must be nonblank")
        if not isinstance(cast(object, self.settings), ExecutionSettings):
            raise TypeError("ExecutionRequest.settings must be an ExecutionSettings")
