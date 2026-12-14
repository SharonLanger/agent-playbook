# M3 decision board

## Alignment · 2026-12-13

The [milestone boundary](../milestone-plan.md#s04m3--one-deterministic-application-agent) calls for one standalone role with an injected harness, observable progress, predictable output and a controlled failure. [M2](../m2-fake-execution/README.md#milestone-status) is merged. Current `main` has the callback, harness, fake and mapper this proposal needs. The existing [Agent ABC](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/agents/agent.py) requires the role to implement `handle_event`. Its task entry point can be role-specific. The two proposed fixture paths are siblings, consistent with the M2 path advisory.

The [stage board](../decisions.md) owns D24–D26 (role and callback), D37–D38 (typed events and known IDs), D42–D49 (delivery, outcomes and exceptions). The [M2 board](../m2-fake-execution/decisions.md) owns D79–D89 (script, mapping and disconnect). M3 can proceed within these contracts. This draft proposes no guarded amendments. CrewAI invocation belongs to M4. Native adapters belong to Stage 05.

| Question | Status | Proposed choice and tradeoff |
|---|---|---|
| Q33 · call and result | Answered for M3 | `await agent.run(request)` returns the harness result. See the [decision below](#q33--one-call-for-fake-and-native-execution). |
| Q34 · event handling | Open | The role implements the existing async handler. The proposal renders the start, mapped text, calls, results and normal finish for the terminal. Proposed placement is directly on `DemoAgent`. Decide whether standalone Python calls display progress automatically or the terminal entry point opts in. |
| Q36 · pacing | Open | The worked command requests a one-second pause per tool call. Keep automated runs at zero. A default for the manual run is still open. |

Anthropic's [Python SRE example](https://platform.claude.com/cookbook/claude-agent-sdk-03-the-site-reliability-agent) displays tool observations as they arrive and handles the terminal result independently. The [open-source OpenAI Agents SDK](https://openai.github.io/openai-agents-python/streaming/) likewise distinguishes visible progress from final output. These examples inform presentation.

## Q33 — One call for fake and native execution

**Agreed direction in design discussion, 2026-12-14.** Sharon asked for the same `run` method and clarified, “I want it to work the same way. Only the real agent loop call in the adapter will change”. For M3, the caller supplies the existing `ExecutionRequest` to `DemoAgent.run(request)` and receives the same `ExecutionResult` the harness returned. The role passes that request and its bound `handle_event` method to the harness. Exceptions propagate through the await. A returned unsuccessful result keeps its status and error.

The local command owns the example request and fake scenario. The selected adapter owns its loop, native settings and event mapping. Using a different adapter in assembly preserves the caller and role code. D22 (injection), D42 (normal return) and D75 (adapter invocation) already establish the shared rules. Q33 specifies the concrete demo method. The M1 `Agent` ABC continues to require `handle_event`.

The [opening proposal](https://github.com/SharonLanger/agent-playbook/blob/99ced320862377c4c974f65da7fffe076daf6c91/designs/stages/04-agent-execution/m3-demo-agent/design.md) used `read_demo_notes()` and a `ReadReport`; the discussion also considered a parameterless `run()`. Both shortcuts give the role ownership of a hard-coded task. The report additionally needs per-run accounting for a count the caller has no requirement to consume. The existing request and result cover this demo.
