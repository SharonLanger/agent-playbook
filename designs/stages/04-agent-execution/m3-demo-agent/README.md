# S04.M3 — Standalone DemoAgent

**Working draft · 2026-12-13.** The first proposal follows two virtual file reads from a local command through DemoAgent, the injected harness and the scripted fake, then back to the caller.

Read the [stage specification](../specifications.md), [stage board](../decisions.md) and [M3 boundary](../milestone-plan.md#s04m3--one-deterministic-application-agent), then the [M3 board](decisions.md), [design example](design.md), [test cases](test-cases.md) and [implementation plan](implementation-plan.md).

| Baseline | Verified revision |
|---|---|
| [Stage 04 workspace, #45](https://github.com/SharonLanger/agent-playbook/pull/45) | [Design base](https://github.com/SharonLanger/agent-playbook/commit/e6a2692513ec44d560c61373c96ba0f6676641da) |
| [Accepted M2 execution path](../m2-fake-execution/README.md#milestone-status) | [Current main](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) |

The next decision is what a Python caller receives from one awaited demo task. Sharon reviews the exact design, test cases and plan together before implementation in a separate PR to `main`.
