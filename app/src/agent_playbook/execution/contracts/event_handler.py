"""The awaited callback signature for shared execution events."""

from collections.abc import Awaitable, Callable

from agent_playbook.execution.events import AgentEvent

type EventHandler = Callable[[AgentEvent], Awaitable[None]]
