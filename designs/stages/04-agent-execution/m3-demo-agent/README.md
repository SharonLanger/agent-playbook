# S04.M3 — Standalone DemoAgent

**Design candidate for Sharon’s approval · 2026-12-14.** A caller supplies an `ExecutionRequest` to `DemoAgent.run` and receives the `ExecutionResult` from the injected harness. The local demonstration selects the scripted adapter and follows two virtual file reads.

Read the [stage specification](../specifications.md), [stage board](../decisions.md) and [M3 boundary](../milestone-plan.md#s04m3--one-deterministic-application-agent), then the [M3 board](decisions.md), [design example](design.md), [test cases](test-cases.md) and [implementation plan](implementation-plan.md).

| Baseline | Verified revision |
|---|---|
| [Stage 04 workspace, #45](https://github.com/SharonLanger/agent-playbook/pull/45) | [Design base](https://github.com/SharonLanger/agent-playbook/commit/e6a2692513ec44d560c61373c96ba0f6676641da) |
| [Accepted M2 execution path](../m2-fake-execution/README.md#milestone-status) | [Current main](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) |

[Q33](decisions.md#q33--one-call-for-fake-and-native-execution) records the invocation. [Q34](decisions.md#q34--provider-independent-event-handling) records provider-independent event handling and opt-in output for Python callers. [Q36](decisions.md#q36--optional-delay-in-the-fake-adapter) records the default full-speed run and the optional pause per fake tool call. Sharon reviews the exact design, test cases and plan together before implementation in a separate PR to `main`.
