"""The deterministic fake's private message format and event translation."""

from dataclasses import dataclass
from enum import Enum, auto

from agent_playbook.execution.contracts.event_mapper import EventMapper
from agent_playbook.execution.events import (
    AgentEvent,
    JsonValue,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
)


@dataclass(frozen=True)
class FakeMetadata:
    notification: str


@dataclass(frozen=True)
class FakeTextBlock:
    text_id: str
    text: str


@dataclass(frozen=True)
class FakeToolUseBlock:
    call_id: str | None
    tool_name: str
    input: dict[str, JsonValue] | None


@dataclass(frozen=True)
class FakeAssistantMessage:
    blocks: tuple[FakeTextBlock | FakeToolUseBlock, ...]


class FakeOutcome(Enum):
    SUCCESS = auto()
    FAILURE = auto()
    UNKNOWN = auto()


@dataclass(frozen=True)
class FakeToolResult:
    output: JsonValue
    outcome: FakeOutcome
    call_id: str | None = None


type FakeMessage = FakeMetadata | FakeAssistantMessage | FakeToolResult

_TOOL_STATUS = {
    FakeOutcome.SUCCESS: ToolStatus.SUCCEEDED,
    FakeOutcome.FAILURE: ToolStatus.FAILED,
    FakeOutcome.UNKNOWN: ToolStatus.UNKNOWN,
}


class FakeEventMapper(EventMapper[FakeMessage]):
    def map(self, message: FakeMessage) -> list[AgentEvent]:
        if isinstance(message, FakeMetadata):
            return []
        if isinstance(message, FakeToolResult):
            return [
                ToolResultObserved(
                    message.call_id, message.output, _TOOL_STATUS[message.outcome]
                )
            ]

        events: list[AgentEvent] = []
        for block in message.blocks:
            if isinstance(block, FakeTextBlock):
                events.append(TextProduced(block.text_id, block.text))
            else:
                events.append(
                    ToolCallObserved(block.call_id, block.tool_name, block.input)
                )
        return events
