"""The execution adapter contract and shared capability error."""

from abc import ABC, abstractmethod

from agent_playbook.execution.contracts.event_handler import EventHandler
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult
from agent_playbook.execution.tool_settings import ToolRequest


class ToolResolutionError(Exception):
    """An unknown tool or unenforceable scope, with the request and reason."""


class ExecutionAdapter[Binding](ABC):
    @abstractmethod
    def resolve_tool(self, request: ToolRequest) -> Binding:
        """Prepare a supported binding before session startup.

        Raise ToolResolutionError for an unknown tool or unenforceable scope.
        """

    @abstractmethod
    async def run(
        self, request: ExecutionRequest, *, on_event: EventHandler
    ) -> ExecutionResult:
        """Prepare this invocation's tools, permissions and model before startup.

        Keep prepared options local to the invocation and await each mapped
        event callback in order. Propagate exceptions after cleanup.
        """
