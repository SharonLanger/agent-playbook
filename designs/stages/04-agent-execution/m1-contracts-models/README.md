# S04.M1 — contracts and typed models

> **Accepted and merged.** Sharon approved the M1 design, tests and plan at [915e5228](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) and accepted [#73](https://github.com/SharonLanger/agent-playbook/pull/73), merged into `main` at [0cb2184e](https://github.com/SharonLanger/agent-playbook/commit/0cb2184ecf5ea2a71158321d48c54214394c1fae).

## Purpose and authority

Define the application-owned interface for an agent, execution adapter and native event mapper, with typed requests, results, initial events, basic settings and permission data. [Stage 04 README](../README.md) owns the canonical milestone status. [Milestone plan](../milestone-plan.md#s04m1--behavioral-contracts-and-typed-data) owns this milestone's boundary. [Specification](../specifications.md) and [decisions](../decisions.md) own the shared requirements and approval history.

The approved M1 snapshot comes from [design PR #72](https://github.com/SharonLanger/agent-playbook/pull/72), based on the stage PR #45 branch. [Review reports](https://github.com/SharonLanger/agent-playbook/blob/9787e1f860ea8837a746e97804e59d8eb6121d97/designs/stages/04-agent-execution/m1-contracts-models/reviews/status.md) preserve per-round findings and final verification. The three contract documents below retain the text approved at [915e5228](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models).

## Read in order

1. Read root [AGENTS.md](../../../../AGENTS.md), [design instructions](../../../AGENTS.md), [charter](../../../charter.md), [principles](../../../principles.md), [architecture](../../../architecture.md), [project structure](../../../project-structure.md), [roadmap](../../../roadmap.md), [progress](../../../progress.md), the [design contract](../../../governance/design-contract.md), [guard register](../../../governance/guarded-files.md), [stage workflow](../../../governance/stage-milestone-workflow.md) and [Codex handover rules](../../../governance/codex-handover-rules.md).
2. Read the entire [Stage 04 specification](../specifications.md), [decision board](../decisions.md), [milestone plan](../milestone-plan.md), [research](../research/README.md) and the relevant [history](../history/README.md). The active records distinguish approved decisions from exploration.
3. Use [design-agent-handover.md](design-agent-handover.md) as the entry brief for this milestone. Work through [design.md](design.md), [test-cases.md](test-cases.md) and [implementation-plan.md](implementation-plan.md) together.

## Milestone status

| Item | State |
|---|---|
| M1 boundary | Approved as recorded in Stage 04 D40/BC03 |
| This detailed design, tests and plan | Approved at [915e5228](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) |
| Implementation and acceptance | [#73](https://github.com/SharonLanger/agent-playbook/pull/73) accepted and merged at [0cb2184e](https://github.com/SharonLanger/agent-playbook/commit/0cb2184ecf5ea2a71158321d48c54214394c1fae). [Review reports](https://github.com/SharonLanger/agent-playbook/blob/9787e1f860ea8837a746e97804e59d8eb6121d97/designs/stages/04-agent-execution/m1-contracts-models/reviews/status.md) |

**Reading the approved snapshot.** The three pinned files retain their original candidate headings. In the design’s validation and immutability paragraphs, read “implementation step 3” and “implementation steps 3–4” against the [pinned implementation plan](implementation-plan.md): step 2 builds the data models and snapshots, step 3 implements the ABCs, and step 4 adds the focused acceptance checks. The [round-three assertion map](https://github.com/SharonLanger/agent-playbook/blob/9787e1f860ea8837a746e97804e59d8eb6121d97/designs/stages/04-agent-execution/m1-contracts-models/reviews/round-03/test-gap.md#m1-traceability) records the executed cases.

The pinned plan maps G1–G10 to the M1 acceptance cases. [Stage goals G11–G16](../specifications.md#current-planning-checkpoint--revision-13) also constrain the handoff. G11 keeps context and telemetry outside the standalone contracts. G12–G14 assign the deterministic fake to M2, DemoAgent to M3, CrewAI to M4 and native proof to Stage 05. G15 keeps #45 open. G16 requires a Pending delta for a boundary change; BC04 remains pending.

**Decisions recorded 2026-12-01.** [D58–D62](../decisions.md#m1-invocation-settings-and-permissions) record one request with four frozen settings groups, model/effort defaults, unattended permissions and recursive access requirements. D54–D56 validation/immutability still apply. See the [current design](design.md) and the [runtime comparison](../research/README.md#unattended-filesystem-scenario).

**2026-12-02.** [D63](../decisions.md#d63--tool-resolution-before-each-agent-starts) settles portable string tool IDs, one required resolver and validation just before each agent starts.

[D64](../decisions.md#d64--one-toolrequest-from-settings-to-resolution) locks the single frozen ToolRequest used by settings and the resolver.

**2026-12-03.** [D68](../decisions.md#d68--file-tool-scopes-and-preapproval) settles the read/write/edit path defaults, recursive folder scope and preapproval boundary.

**Decisions included in the approved package.** Use [D69](../decisions.md#d69--scoped-denial-entries) for explicit denial entries. [D71](../decisions.md#d71--default-scope-of-a-file-tool-denial) sets the default denial scope. [D72/D73](../specifications.md#tool-resolution-outcomes) settle tool resolution outcomes. [D75](../specifications.md#preparing-tools-inside-run) supersedes D74. The harness passes the request and handler once, and the adapter prepares each tool before native startup. [D76](../specifications.md#model-selection) also places model selection inside `run`. [D77](../specifications.md#whole-file-writes) settles write creation and replacement. [D78](../specifications.md#file-deletion) assigns deletion to Stage 05. The [declarations](design.md#candidate-declarations), [acceptance cases](test-cases.md#concrete-fixtures-and-expected-results) and [traceability table](implementation-plan.md#requirements-to-acceptance) are the frozen baseline. [RU01/RU02](../repository-updates.md#proposed-guarded-amendments-for-c01-and-q12) record the matching guarded changes.
