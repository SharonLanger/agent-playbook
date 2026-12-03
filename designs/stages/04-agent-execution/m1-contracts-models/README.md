# S04.M1 — contracts and typed models

> Draft design workspace. The Stage 04 boundary is approved. This milestone's detailed design, tests, implementation plan and implementation remain unapproved.

## Purpose and authority

Define the application-owned interface for an agent, execution adapter and native event mapper, with typed requests, results, initial events, basic settings and permission data. [Stage 04 README](../README.md) owns the canonical milestone status. [Milestone plan](../milestone-plan.md#s04m1--behavioral-contracts-and-typed-data) owns this milestone's boundary. [Specification](../specifications.md) and [decisions](../decisions.md) own the shared requirements and approval history.

This package is a focused design proposal based on Stage 04 PR #45 at `b9d912fa5a8e984885d1808147cdb10297575ed5`, alongside main `d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7`. This PR targets the Stage 04 design branch. Its approval and merge into that branch do not merge or close PR #45. Implementation needs a separate PR against main after the detailed contract, test cases and implementation plan are approved and pinned.

## Read in order

1. Read root [AGENTS.md](../../../../AGENTS.md), [design instructions](../../../AGENTS.md), [charter](../../../charter.md), [principles](../../../principles.md), [architecture](../../../architecture.md), [project structure](../../../project-structure.md), [roadmap](../../../roadmap.md), [progress](../../../progress.md), the [design contract](../../../governance/design-contract.md), [guard register](../../../governance/guarded-files.md), [stage workflow](../../../governance/stage-milestone-workflow.md) and [Codex handover rules](../../../governance/codex-handover-rules.md).
2. Read the entire [Stage 04 specification](../specifications.md), [decision board](../decisions.md), [milestone plan](../milestone-plan.md), [research](../research/README.md) and the relevant [history](../history/README.md). The active records distinguish approved decisions from exploration.
3. Use [design-agent-handover.md](design-agent-handover.md) as the entry brief for this milestone. Work through [design.md](design.md), [test-cases.md](test-cases.md) and [implementation-plan.md](implementation-plan.md) together.

## Draft status

| Item | State |
|---|---|
| M1 boundary | Approved as recorded in Stage 04 D40/BC03 |
| This detailed design, tests and plan | Candidate for Sharon’s review, awaiting exact-SHA approval |
| Implementation PR, verification, Sharon's acceptance | None, pending |

**Current decisions (2026-12-01).** [D58–D62](../decisions.md#m1-invocation-settings-and-permissions) record one request with four frozen settings groups, model/effort defaults, unattended permissions and recursive access requirements. D54–D56 validation/immutability still apply. See the [current design](design.md) and the [runtime comparison](../research/README.md#unattended-filesystem-scenario).

**2026-12-02.** [D63](../decisions.md#d63--tool-resolution-before-each-agent-starts) settles portable string tool IDs, one required resolver and validation just before each agent starts.

[D64](../decisions.md#d64--one-toolrequest-from-settings-to-resolution) locks the single frozen ToolRequest used by settings and the resolver.

**2026-12-03.** [D68](../decisions.md#d68--file-tool-scopes-and-preapproval) settles the read/write/edit path defaults, recursive folder scope and preapproval boundary.

**Remaining before approval.** Use [D69](../decisions.md#d69--scoped-denial-entries) for explicit denial entries. [D71](../decisions.md#d71--default-scope-of-a-file-tool-denial) sets the default denial scope. [D72/D73](../specifications.md#tool-resolution-outcomes) settle tool resolution outcomes. [D75](../specifications.md#preparing-tools-inside-run) supersedes D74. The harness passes the request and handler once, and the adapter prepares each tool before native startup. [D76](../specifications.md#model-selection) also places model selection inside `run`. [D77](../specifications.md#whole-file-writes) settles write creation and replacement. [D78](../specifications.md#file-deletion) assigns deletion to Stage 05. The [candidate declarations](design.md#candidate-declarations), [concrete acceptance cases](test-cases.md#concrete-fixtures-and-expected-results) and [traceability table](implementation-plan.md#requirements-to-acceptance) are ready for review together. Before implementation, record approval of the pinned package and of the M1 ownership/paths in C01/Q12. Once those are settled, any parallel documentation work must follow that same baseline.
