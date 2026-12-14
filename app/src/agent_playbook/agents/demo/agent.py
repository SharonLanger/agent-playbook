"""An application agent that displays shared execution events when requested."""

from typing import TextIO

from agent_playbook.agents.agent import Agent
from agent_playbook.execution.events import (
    AgentEvent,
    ExecutionFinished,
    ExecutionStarted,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
)
from agent_playbook.execution.harness import Harness
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionResult


class DemoAgent(Agent):
    def __init__(
        self, harness: Harness[object], *, output: TextIO | None = None
    ) -> None:
        self._harness = harness
        self._output = output

    async def run(self, request: ExecutionRequest) -> ExecutionResult:
        return await self._harness.run(request, on_event=self.handle_event)

    async def handle_event(self, event: AgentEvent) -> None:
        if self._output is None:
            return

        match event:
            case ExecutionStarted():
                line = "DemoAgent started"
            case TextProduced(text=text):
                line = text
            case ToolCallObserved(tool_call_id=call_id, tool_name=name, input=payload):
                prefix = f"{call_id}  " if call_id is not None else ""
                path = payload.get("path") if payload is not None else None
                suffix = f" {path}" if isinstance(path, str) else ""
                line = f"{prefix}{name}{suffix}"
            case ToolResultObserved(tool_call_id=call_id, status=status):
                prefix = f"{call_id}  " if call_id is not None else ""
                line = f"{prefix}{status}"
            case ExecutionFinished(result=result):
                line = f"Finished  {result.status}"

        print(line, file=self._output, flush=True)
