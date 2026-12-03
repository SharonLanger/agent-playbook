"""The outcome reported by an agent execution."""

from dataclasses import dataclass
from enum import StrEnum
from typing import cast


class ExecutionStatus(StrEnum):
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    INDETERMINATE = "indeterminate"


@dataclass(frozen=True)
class ExecutionResult:
    status: ExecutionStatus
    final_text: str | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(cast(object, self.status), ExecutionStatus):
            raise TypeError("ExecutionResult.status must be an ExecutionStatus")
        if self.final_text is not None and not isinstance(
            cast(object, self.final_text), str
        ):
            raise TypeError("ExecutionResult.final_text must be a string or None")
        if self.error is not None and not isinstance(cast(object, self.error), str):
            raise TypeError("ExecutionResult.error must be a string or None")
        if self.status is ExecutionStatus.COMPLETED and self.error is not None:
            raise ValueError(
                "ExecutionResult.error must be None when status is completed"
            )
