"""The event handling contract for an application agent role."""

from abc import ABC, abstractmethod

from agent_playbook.execution.events import AgentEvent


class Agent(ABC):
    @abstractmethod
    async def handle_event(self, event: AgentEvent) -> None:
        """Observe a shared execution event."""
