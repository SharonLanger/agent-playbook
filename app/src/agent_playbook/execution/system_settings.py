"""Working directory and supplemental instructions for one invocation."""

from dataclasses import dataclass
from typing import cast


@dataclass(frozen=True)
class SystemSettings:
    working_directory: str | None = None
    additional_instructions: str | None = None

    def __post_init__(self) -> None:
        if self.working_directory is not None:
            if not isinstance(cast(object, self.working_directory), str):
                raise TypeError(
                    "SystemSettings.working_directory must be a string or None"
                )
            if not self.working_directory.strip():
                raise ValueError("SystemSettings.working_directory must be nonblank")
        if self.additional_instructions is not None and not isinstance(
            cast(object, self.additional_instructions), str
        ):
            raise TypeError(
                "SystemSettings.additional_instructions must be a string or None"
            )
