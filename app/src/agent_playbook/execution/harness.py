"""Lifecycle delivery around a single provider-independent execution."""

from agent_playbook.execution.contracts.event_handler import EventHandler
from agent_playbook.execution.contracts.execution_adapter import ExecutionAdapter
from agent_playbook.execution.events import ExecutionFinished, ExecutionStarted
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult


class Harness[Binding]:
    def __init__(self, adapter: ExecutionAdapter[Binding]) -> None:
        self._adapter = adapter

    async def run(
        self, request: ExecutionRequest, *, on_event: EventHandler
    ) -> ExecutionResult:
        await on_event(ExecutionStarted())
        result = await self._adapter.run(request, on_event=on_event)
        await on_event(ExecutionFinished(result))
        return result
