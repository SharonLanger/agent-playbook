# S04.M3 — Standalone DemoAgent

**Final implementation review passed · 2026-12-14.** A caller supplies an `ExecutionRequest` to `DemoAgent.run` and receives the `ExecutionResult` from the injected harness. The local demonstration selects the scripted adapter and follows two virtual file reads.

Read the [stage specification](../specifications.md), [stage board](../decisions.md) and [M3 boundary](../milestone-plan.md#s04m3--one-deterministic-application-agent), then the [M3 board](decisions.md), [design example](design.md), [test cases](test-cases.md) and [implementation plan](implementation-plan.md).

| Baseline | Verified revision |
|---|---|
| [Stage 04 workspace, #45](https://github.com/SharonLanger/agent-playbook/pull/45) | [Design base](https://github.com/SharonLanger/agent-playbook/commit/e6a2692513ec44d560c61373c96ba0f6676641da) |
| [Accepted M2 execution path](../m2-fake-execution/README.md#milestone-status) | [Current main](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) |

[Q33](decisions.md#q33--one-call-for-fake-and-native-execution) records the invocation. [Q34](decisions.md#q34--provider-independent-event-handling) records provider-independent event handling and opt-in output for Python callers. [Q36](decisions.md#q36--optional-delay-in-the-fake-adapter) records the default full-speed run and the optional pause per fake tool call. Use the [copyable Codex implementation handoff](codex-handoff.md). [Implementation PR #78](https://github.com/SharonLanger/agent-playbook/pull/78) targets `main`. The [final design-session review](reviews/final-design-review.md) passed at the reviewed code/test candidate and confirmed the published-head macOS release result. Sharon’s acceptance is pending.

## Approval record

Sharon approved the M3 design, test cases and implementation plan on 2026-12-14 at [`d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698`](https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent) and authorized recording those three paths in the guarded-file register.

In response to the design session’s summary of that exact revision and the proposed guarded-register entry, Sharon wrote:

> Okay, I approve this. And let's make sure route all the test cases, everything we need here. And yeah basically the codecs before. And make sure we are ready. And yeah tell me if we're not ready, we can do this later. If everything is ready, just tell me the keys and write the prompt so I can copy and give to Codex

This approval covers the three documents, including every M3-T01–T06 subcase and the manual acceptance procedure. The six IDs describe planned coverage. Implementation verification, independent reviews, final design-session review, acceptance and merge are separate steps.
