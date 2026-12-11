# S04.M2 — harness and deterministic fake execution

**M2 accepted and merged.** Sharon approved the [M2 design, test cases and implementation plan](https://github.com/SharonLanger/agent-playbook/tree/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution) and accepted [#76](https://github.com/SharonLanger/agent-playbook/pull/76), merged into `main` at [4a199732](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69). The design lives on the [Stage 04 design branch](https://github.com/SharonLanger/agent-playbook/pull/45) through [#74](https://github.com/SharonLanger/agent-playbook/pull/74).

## Start here

1. Read the [stage index](../README.md#canonical-milestone-and-readiness-index) and its repository reading order, then the [M2 boundary](../milestone-plan.md#s04m2--common-wrapper-and-deterministic-execution), [specification](../specifications.md), [stage decisions](../decisions.md), [M2 decisions and open questions](decisions.md) and [research](../research/README.md).
2. Use the [frozen M1 design](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/design.md), its [acceptance cases and M2 follow-through](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/test-cases.md), and the [implementation merged in #73](https://github.com/SharonLanger/agent-playbook/tree/0cb2184ecf5ea2a71158321d48c54214394c1fae/app/src/agent_playbook/execution) as the starting contract.
3. Read the approved [design](design.md), [test cases](test-cases.md) and [implementation plan](implementation-plan.md). The [requirements-to-acceptance map](implementation-plan.md#requirements-to-acceptance) connects M2-T01–T09 to implementation and verification.

## Milestone status

| Record | Evidence |
|---|---|
| Approved design, test cases and implementation plan | [ba43312d](https://github.com/SharonLanger/agent-playbook/commit/ba43312d2997c24e8002f6e162ad108da01a7a8a). The [review index](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/reviews/status.md) preserves Sharon’s approval message and the review history. |
| Final implementation review | Both independent reviewers passed [d4347d07](https://github.com/SharonLanger/agent-playbook/commit/d4347d072229be22445ea3ae3bb152fbae491478) in round five. The subsequent [published head](https://github.com/SharonLanger/agent-playbook/compare/d4347d072229be22445ea3ae3bb152fbae491478...bb3e12ef5b6fa6f75bf0101955a2979bd5353d02) added review records. |
| Acceptance and merge | Sharon accepted [#76](https://github.com/SharonLanger/agent-playbook/pull/76). The merge at [4a199732](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) contains the reviewed application tree. |
| Verification | 231 execution tests passed, including 135 M2 cases. The full gate passed 811 tests. The [verification report](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/reviews/round-05/orchestrator.md) records the installed-wheel checks. [Hosted macOS quality check](https://github.com/SharonLanger/agent-playbook/actions/runs/48809665808). |
| Follow-up | [F01](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/follow-ups.md) records an open design question for a fake scenario that declares one path to be both a file and a parent of another file. It is advisory. M3 can use consistent paths. |

## Implemented paths

Paths are relative to `app/src/agent_playbook/` at the implementation merge.

| Path on main | Responsibility |
|---|---|
| [execution/harness.py](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/harness.py) | `Harness` sends start, invokes the adapter with the caller’s handler, and sends finish on a returned result. |
| [execution/adapters/fake.py](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake.py) | `FakeAdapter` runs the configured `FakeAction` sequence with the request and permissions supplied for that invocation. |
| [execution/adapters/fake_mapper.py](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake_mapper.py) | `FakeEventMapper` translates the fake’s provider-shaped messages into shared events. |

The [execution tests](https://github.com/SharonLanger/agent-playbook/tree/4a199732bca8760d04185aa80866bccf620c8f69/app/tests/execution) exercise the production entry points. The [round-five acceptance report](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/reviews/round-05/test-gap.md) maps the checks to the approved cases.

## Outcome

A caller passes an M1 request through the harness. The injected fake adapter prepares the invocation, maps scripted native messages into the same typed events a role would consume, and returns a controlled result or raises a controlled failure. Under [D86](decisions.md#d86--reuse-a-configured-fake-across-independent-runs), overlapping runs can use the same configured fake while each retains its own request, permissions and event handler. Under [D88](decisions.md#d88--scenario-controlled-disconnect), a scenario can disconnect after a chosen number of completed tool actions. A recording handler provides evidence in tests. The demo role belongs to M3, CrewAI wiring to M4 and real providers to Stage 05.

[D79](decisions.md#d79--configurable-simulated-tool-call-count) settles the first part of Q36. Under [D84](decisions.md#d84--one-simulated-call-per-ordered-action), the length of the fake’s ordered action sequence gives the planned call count. [D87](decisions.md#d87--fake-setup-requires-an-action-sequence) requires the author to supply the sequence at setup. Under [D85](decisions.md#d85--an-explicitly-empty-action-sequence-is-valid), an explicitly empty sequence gives a run with zero tool calls. [D80](decisions.md#d80--scenario-selects-simulated-tools-and-order) lets the scenario choose the tools and their order within the request’s permissions. Under [D81](decisions.md#d81--scenarios-describe-actions), the author describes actions and the fake generates the messages for the mapper. [D82](decisions.md#d82--default-payloads-and-per-action-overrides) lets the author customize a single action’s input or output while other actions use their defaults. [D83](decisions.md#d83--default-success-and-optional-final-result) defaults the run to success and lets the scenario supply an explicit final result.
