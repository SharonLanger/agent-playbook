"""Shared tool declarations and the available tools for one invocation."""

from dataclasses import dataclass
from typing import cast

__all__ = ["ToolRequest", "ToolSettings"]

_FILE_TOOLS = frozenset({"read_file", "write_file", "edit_file"})


@dataclass(frozen=True)
class ToolRequest:
    tool_id: str
    values: tuple[str, ...] | None = None

    def __post_init__(self) -> None:
        if not isinstance(cast(object, self.tool_id), str):
            raise TypeError("ToolRequest.tool_id must be a string")
        if not self.tool_id.strip():
            raise ValueError("ToolRequest.tool_id must be nonblank")
        if self.values is not None:
            if not isinstance(cast(object, self.values), tuple):
                raise TypeError("ToolRequest.values must be a tuple of strings or None")
            for index, value in enumerate(self.values):
                if not isinstance(cast(object, value), str):
                    raise TypeError(f"ToolRequest.values[{index}] must be a string")
                if self.tool_id in _FILE_TOOLS and not value.strip():
                    raise ValueError(
                        f"ToolRequest.values[{index}] must be a nonblank path"
                    )


@dataclass(frozen=True)
class ToolSettings:
    """None requests provider defaults. An empty tuple exposes zero tools."""

    available: tuple[ToolRequest, ...] | None = None

    def __post_init__(self) -> None:
        if self.available is not None:
            validate_tool_requests(self.available, "ToolSettings.available")


def validate_tool_requests(requests: tuple[ToolRequest, ...], field: str) -> None:
    if not isinstance(cast(object, requests), tuple):
        raise TypeError(f"{field} must be a tuple of ToolRequest")
    for index, request in enumerate(requests):
        if not isinstance(cast(object, request), ToolRequest):
            raise TypeError(f"{field}[{index}] must be a ToolRequest")
