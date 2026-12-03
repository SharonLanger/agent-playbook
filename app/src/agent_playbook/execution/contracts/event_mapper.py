"""The contract for translating native messages into shared events."""

from abc import ABC, abstractmethod

from agent_playbook.execution.events import AgentEvent


class EventMapper[NativeMessage](ABC):
    @abstractmethod
    def map(self, message: NativeMessage) -> list[AgentEvent]:
        """Return the events in delivery order, or an empty list."""
