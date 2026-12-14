# S04.M3 — Standalone DemoAgent

**Accepted and merged · 2026-12-14.** A caller supplies an `ExecutionRequest` to `DemoAgent.run` and receives the `ExecutionResult` from the injected harness. The local demonstration selects the scripted adapter and follows two virtual file reads.

Read the [stage specification](../specifications.md), [stage board](../decisions.md) and [M3 boundary](../milestone-plan.md#s04m3--one-deterministic-application-agent), then the [M3 board](decisions.md), [design example](design.md), [test cases](test-cases.md) and [implementation plan](implementation-plan.md).

| Baseline | Verified revision |
|---|---|
| [Stage 04 workspace, #45](https://github.com/SharonLanger/agent-playbook/pull/45) | [Design base](https://github.com/SharonLanger/agent-playbook/commit/e6a2692513ec44d560c61373c96ba0f6676641da) |
| [Accepted M2 execution path](../m2-fake-execution/README.md#milestone-status) | [M2 merge on main](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) |

[Q33](decisions.md#q33--one-call-for-fake-and-native-execution) records the invocation. [Q34](decisions.md#q34--provider-independent-event-handling) records provider-independent event handling and opt-in output for Python callers. [Q36](decisions.md#q36--optional-delay-in-the-fake-adapter) records the default full-speed run and the optional pause per fake tool call.

## Milestone status

Sharon accepted M3 on 2026-12-14 and authorized the implementation merge followed by the design merge into the Stage 04 branch. [#78](https://github.com/SharonLanger/agent-playbook/pull/78) merged into `main` at [9f95ad5b](https://github.com/SharonLanger/agent-playbook/commit/9f95ad5b7bf4bba84a4fc5ed968f8cc7f8c63fb5). [#77](https://github.com/SharonLanger/agent-playbook/pull/77) carries the approved design and this acceptance record into [#45](https://github.com/SharonLanger/agent-playbook/pull/45).

| Evidence | Result |
|---|---|
| [Final design-session review](reviews/final-design-review.md) | Both independent reviewers passed the same candidate in round one. The final review verified all six M3 cases, the three CLI demonstrations and the installed wheel. |
| [macOS release check](https://github.com/SharonLanger/agent-playbook/actions/runs/49298446078) | All 839 tests and installed-release verification passed at the published head. |
| [CLI guide](https://github.com/SharonLanger/agent-playbook/blob/9f95ad5b7bf4bba84a4fc5ed968f8cc7f8c63fb5/app/docs/cli.md#standalone-demoagent) | Run at full speed, watch two calls over about 30 seconds with `--delay 15`, or use `--disconnect` to see the controlled failure. |

The [implementation handoff](codex-handoff.md) preserves the original test and review instructions. The [M4 boundary](../milestone-plan.md#s04m4--maintained-crewai-demonstration) identifies the workflow and context compatibility check for the next design.

## Approval record

Sharon approved the M3 design, test cases and implementation plan on 2026-12-14 at [`d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698`](https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent) and authorized recording those three paths in the guarded-file register.

In response to the design session’s summary of that exact revision and the proposed guarded-register entry, Sharon wrote:

> Okay, I approve this. And let's make sure route all the test cases, everything we need here. And yeah basically the codecs before. And make sure we are ready. And yeah tell me if we're not ready, we can do this later. If everything is ready, just tell me the keys and write the prompt so I can copy and give to Codex

This approval covers the three documents, including every M3-T01–T06 subcase and the manual acceptance procedure. The six IDs describe planned coverage. Implementation verification, independent reviews, final design-session review, acceptance and merge are separate steps.
