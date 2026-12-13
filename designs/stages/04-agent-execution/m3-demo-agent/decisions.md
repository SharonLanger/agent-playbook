# M3 decision board

## Alignment · 2026-12-13

The [milestone boundary](../milestone-plan.md#s04m3--one-deterministic-application-agent) calls for one standalone role with an injected harness, observable progress, predictable output and a controlled failure. [M2](../m2-fake-execution/README.md#milestone-status) is merged. Current `main` has the callback, harness, fake and mapper this proposal needs. The existing [Agent ABC](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/agents/agent.py) requires the role to implement `handle_event`. Its task entry point can be role-specific. The two proposed fixture paths are siblings, consistent with the M2 path advisory.

The [stage board](../decisions.md) owns D24–D26 (role and callback), D37–D38 (typed events and known IDs), D42–D49 (delivery, outcomes and exceptions). The [M2 board](../m2-fake-execution/decisions.md) owns D79–D89 (script, mapping and disconnect). M3 can proceed within these contracts. This draft proposes no guarded amendments. CrewAI invocation belongs to M4. Native adapters belong to Stage 05.

| Question | Status | Proposed choice and tradeoff |
|---|---|---|
| Q33 · call and result | Open for Sharon | Give the demo a fixed task, `await agent.read_demo_notes()`. Return either a typed `ReadReport` containing execution status, the number of successful reads and any returned error, or the existing `ExecutionResult`. The report gives a caller a fact derived from the actual tool results. The existing result saves one type and carries overall status, optional text and error. |
| Q34 · event handling | Open | The role implements the existing async handler. The proposal renders the start, mapped text, calls, results and normal finish for the terminal. If Q33 selects a read count, collect it for one invocation. Decide whether a helper has a concrete responsibility after choosing the result. |
| Q36 · pacing | Open | The worked command requests a one-second pause per tool call. Keep automated runs at zero. A default for the manual run is still open. |

Anthropic's [Python SRE example](https://platform.claude.com/cookbook/claude-agent-sdk-03-the-site-reliability-agent) displays tool observations as they arrive and handles the terminal result independently. The [open-source OpenAI Agents SDK](https://openai.github.io/openai-agents-python/streaming/) likewise distinguishes visible progress from final output. These examples inform presentation. The choice of return type belongs to M3.
