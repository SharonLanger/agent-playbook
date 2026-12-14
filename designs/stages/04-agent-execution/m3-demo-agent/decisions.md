# M3 decision board

## Alignment · 2026-12-13

The [milestone boundary](../milestone-plan.md#s04m3--one-deterministic-application-agent) calls for one standalone role with an injected harness, observable progress, predictable output and a controlled failure. [M2](../m2-fake-execution/README.md#milestone-status) is merged. Current `main` has the callback, harness, fake and mapper this proposal needs. The existing [Agent ABC](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/agents/agent.py) requires the role to implement `handle_event`. Its task entry point can be role-specific. The two proposed fixture paths are siblings, consistent with the M2 path advisory.

The [stage board](../decisions.md) owns D24–D26 (role and callback), D37–D38 (typed events and known IDs), D42–D49 (delivery, outcomes and exceptions). The [M2 board](../m2-fake-execution/decisions.md) owns D79–D89 (script, mapping and disconnect). M3 can proceed within these contracts. This draft proposes no guarded amendments. CrewAI invocation belongs to M4. Native adapters belong to Stage 05.

| Question | Status | Proposed choice and tradeoff |
|---|---|---|
| Q33 · call and result | Answered for M3 | `await agent.run(request)` returns the harness result. See the [decision below](#q33--one-call-for-fake-and-native-execution). |
| Q34 · event handling | Answered for M3 | The ordinary `Agent` subclass handles shared events in its own method. The local command supplies stdout. See [Q34](#q34--provider-independent-event-handling). |
| Q36 · pacing | Answered for M3 | The full-speed default skips the wait. The optional CLI flag supplies seconds per scripted action to the fake. See [Q36](#q36--optional-delay-in-the-fake-adapter). |

Anthropic's [Python SRE example](https://platform.claude.com/cookbook/claude-agent-sdk-03-the-site-reliability-agent) displays tool observations as they arrive and handles the terminal result independently. The [open-source OpenAI Agents SDK](https://openai.github.io/openai-agents-python/streaming/) likewise distinguishes visible progress from final output. These examples inform presentation.

## Q33 — One call for fake and native execution

**Agreed direction in design discussion, 2026-12-14.** Sharon asked for the same `run` method and clarified, “I want it to work the same way. Only the real agent loop call in the adapter will change”. For M3, the caller supplies the existing `ExecutionRequest` to `DemoAgent.run(request)` and receives the same `ExecutionResult` the harness returned. The role passes that request and its bound `handle_event` method to the harness. Exceptions propagate through the await. A returned unsuccessful result keeps its status and error.

The local command owns the example request and fake scenario. The selected adapter owns its loop, native settings and event mapping. Using a different adapter in assembly preserves the caller and role code. D22 (injection), D42 (normal return) and D75 (adapter invocation) already establish the shared rules. Q33 specifies the concrete demo method. The M1 `Agent` ABC continues to require `handle_event`.

The [opening proposal](https://github.com/SharonLanger/agent-playbook/blob/99ced320862377c4c974f65da7fffe076daf6c91/designs/stages/04-agent-execution/m3-demo-agent/design.md) used `read_demo_notes()` and a `ReadReport`; the discussion also considered a parameterless `run()`. Both shortcuts give the role ownership of a hard-coded task. The report additionally needs per-run accounting for a count the caller has no requirement to consume. The existing request and result cover this demo.

## Q34 — Provider-independent event handling

**Agreed in design discussion, 2026-12-14.** Sharon accepted the simple handler with the condition that DemoAgent works like other application agents and the simulation lives in the injected adapter. D22 and D24–D26 on the [stage board](../decisions.md) already govern adapter injection and role-owned handling. This entry records how M3 applies those rules.

`DemoAgent` inherits `Agent`. Its required `async handle_event(event)` consumes the five shared event variants directly. The constructor accepts an optional keyword-only text stream, `output`. The default is quiet. The standalone command supplies `sys.stdout` for live output. Providing a stream changes presentation only. The role has no dependency on fake types, scripted actions, provider SDKs or the adapter's identity. The command owns adapter selection, the fixture and the simulated disconnect.

Always printing would make ordinary callers inherit terminal output. A separate handler class or module would only forward this small method. The original read counter was already retired under Q33. The concrete role needs none of those additions.

## Q36 — Optional delay in the fake adapter

**Agreed in design discussion, 2026-12-14.** Sharon accepted full speed by default and asked for an approximately 30-second watchable run, with timing confined to the fake adapter so DemoAgent and the harness work identically.

Use the existing proposed `--delay SECONDS` spelling and give it one meaning: seconds per scripted tool action. The local command passes that value to the concrete `FakeAdapter` at construction. After delivering a tool call, the fake waits before delivering its result. With two reads, `--delay 15` adds two 15-second pauses. Startup, output and scheduling add some overhead. Omitting the flag or using zero adds no wait. A disconnect after the first result incurs one pause.

A total-duration option would need to distribute time across actions. Sleeping in the role would slow its handler with any adapter. One optional setting on the existing fake preserves the M2 default and isolates simulated latency. The M3 portion of Q36 already includes configurable demo timing. The M2 constructor on the verified implementation baseline has no delay option. M3 will add it. The shared execution interfaces and frozen M2 records do not need an amendment.
