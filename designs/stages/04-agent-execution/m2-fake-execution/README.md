# S04.M2 — harness and deterministic fake execution

**Draft design workspace.** M1 is accepted and merged on main. Sharon will review the M2 design, test cases and implementation plan together before a separate implementation handoff.

## Start here

1. Read the [stage index](../README.md#canonical-milestone-and-readiness-index) and its repository reading order, then the [M2 boundary](../milestone-plan.md#s04m2--common-wrapper-and-deterministic-execution), [specification](../specifications.md), [stage decisions](../decisions.md), [M2 decisions and open questions](decisions.md) and [research](../research/README.md).
2. Use the [frozen M1 design](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/design.md), its [acceptance cases and M2 follow-through](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/test-cases.md), and the [implementation merged in #73](https://github.com/SharonLanger/agent-playbook/tree/0cb2184ecf5ea2a71158321d48c54214394c1fae/app/src/agent_playbook/execution) as the starting contract.
3. Use [design.md](design.md), [test-cases.md](test-cases.md) and [implementation-plan.md](implementation-plan.md) to settle the remaining M2 choices with Sharon. The [stage PR #45](https://github.com/SharonLanger/agent-playbook/pull/45) holds the high-level design.

## Outcome

A caller passes an M1 request through the harness. The injected fake adapter prepares the invocation, maps scripted native messages into the same typed events a role would consume, and returns a controlled result or raises a controlled failure. A recording handler provides evidence in tests. The demo role belongs to M3, CrewAI wiring to M4 and real providers to Stage 05.

[D79](decisions.md#d79--configurable-simulated-tool-call-count) settles the first part of Q36. Under [D84](decisions.md#d84--one-simulated-call-per-ordered-action), the length of the fake’s ordered action sequence gives the planned call count. Under [D85](decisions.md#d85--an-explicitly-empty-action-sequence-is-valid), an explicitly empty sequence gives a run with zero tool calls. [D80](decisions.md#d80--scenario-selects-simulated-tools-and-order) lets the scenario choose the tools and their order within the request’s permissions. Under [D81](decisions.md#d81--scenarios-describe-actions), the author describes actions and the fake generates the messages for the mapper. [D82](decisions.md#d82--default-payloads-and-per-action-overrides) lets the author customize a single action’s input or output while other actions use their defaults. [D83](decisions.md#d83--default-success-and-optional-final-result) defaults the run to success and lets the scenario supply an explicit final result.
