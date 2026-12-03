# Design agent handover — S04.M1

Sharon approved the [M1 design, tests and implementation plan](README.md#milestone-status), then accepted the implementation on main. For ongoing work use the [M2 boundary](../milestone-plan.md#s04m2--common-wrapper-and-deterministic-execution) and [M2 design PR #74](https://github.com/SharonLanger/agent-playbook/pull/74). The sections below preserve the instructions used before M1 acceptance.

## Historical continuation point — review of the M1 design candidate

[D64](../decisions.md#d64--one-toolrequest-from-settings-to-resolution) settles the input shape for settings and resolution. The [specification](../specifications.md#shared-tool-request) shows the reviewer's execution request. [D65](../decisions.md#d65--event-identifier-validation) settles event ID string constraints. [D66](../specifications.md#event-payload-containers) settles constructor containers. Remaining data details include the export helper declaration and validation diagnostics. [D68](../specifications.md#file-tool-scopes) supersedes D67’s empty-tuple rule. Read, write and edit use the same file/folder scope for availability and preapproval. [D69](../decisions.md#d69--scoped-denial-entries) settles the denial entry type and records the native Edit/Write limitation. [D70](../decisions.md#d70--edit-and-write-permissions-in-the-mvp) accepts that shared path policy for the MVP. [D71](../specifications.md#scoped-denials) settles the denial defaults. [D72/D73](../specifications.md#tool-resolution-outcomes) settle success and failure. [D75](../specifications.md#preparing-tools-inside-run) supersedes D74. The harness calls `run(request, *, on_event)` once. The adapter checks tools and required scopes inside that call before native startup. [D76](../specifications.md#model-selection) answers model resolution. Each adapter maps the tier and effort inside `run`. [D77](../specifications.md#whole-file-writes) settles creating or replacing a whole file. [D78](../specifications.md#file-deletion) defers deletion to Stage 05. Present the [candidate declarations](design.md#candidate-declarations), stable acceptance cases and traced implementation steps at a single SHA. Obtain explicit approval of the technical package and settle its execution ownership and file placement before issuing the copyable implementation handoff. The [guarded proposal](../repository-updates.md#proposed-guarded-amendments-for-c01-and-q12) records the logical differences.

## Earlier continuation point — per-agent resolution, 2026-12-02

Start with [D63](../decisions.md#d63--tool-resolution-before-each-agent-starts) and the [current action list](design.md#open-contract-choices). Tool IDs are portable strings. Each adapter must resolve the current agent's requests before its session starts. The next policy choice is how to represent recursive access in PermissionSettings. Prepare the resolver's request, binding and error declarations with that schema. Model resolution is a separate open API question.

## Earlier continuation point — 2026-12-01

Start with [D58–D62](../decisions.md#m1-invocation-settings-and-permissions), the [specification](../specifications.md#m1-invocation-contract) and the [provider review](../research/README.md#unattended-filesystem-scenario). Use the [open contract choices in M1](design.md#open-contract-choices) as the active action list. The previously illustrated tool-name tuples do not express an exclusive path boundary. Bring back a minimal schema for read/edit scope and tool identifiers, plus the proposed resolver declaration. Native enforcement evidence belongs in Stage 05.

## Earlier continuation point — 2026-11-26

Read the [current M1 decision reconciliation](../decisions.md#current-m1-decision-reconciliation--2026-11-26) before turning an older question table into new questions for Sharon. It maps all seven reported open-item categories to settled choices, precise remaining work and owners. Earlier dated checkpoints retain history; later explicit decisions govern their answered portions.

The current package includes D54 construction-time validation, D55 standard validation exceptions and D56 deeply immutable events. Preserve these alongside D24–D49. Sharon authorized consolidating the history and suggested continuing M1 in the originating conversation; a new session is optional. The repository records remain the continuation source whichever session works next.

M1 is ready for further detailed design, not implementation. No whole-package approval SHA or active implementation handoff exists. Keep #72 and #45 draft/open; #72 targets #45's branch, and #45 merges last.

## Objective

Design a small, enforceable typed contract that lets application agents consume shared events and lets later fake, Claude and Codex adapters implement a common execution boundary. M1 implements contracts and data only. The application already has Python workflow infrastructure, CrewAI Flows, context, tracing and logging. Reuse those contracts where M1 actually needs them. M1 is independently testable without constructing workflow context, a model, native provider, logging service or CrewAI Flow.

## Accepted starting points

- D25/D26 accept three separate ABCs, `Agent.handle_event(event)`, `ExecutionAdapter.run(request, *, on_event)` under D75 and `EventMapper.map(native_message)`. `EventHandler` is a typed async callable. Roles handle their own events, adapters stay role agnostic.
- D34/D36–D38 accept five initial event classes, the agreed event/result field baseline, frozen dataclasses, a union type for `AgentEvent`, status enums, match dispatch, and no invented tool-call/result pairing.
- D42–D49 settle normal lifecycle ownership, sequential awaited event delivery, fail-fast callback/adapter exceptions, terminal notification suppression on those exception paths, and preservation of a primary exception with secondary cleanup evidence.
- D39–D41/BC03 keep M1–M3 standalone and gate M4 on its actual workflow/context dependencies. D50/D51 set replaceability and eventual coder/reviewer use as the product target. They do not expand M1 into a real provider or role workflow.
- D16–D18/D21 distinguish tool availability, automatic approval and denial; require autonomous operation or clear failure, native enforcement through supported controls and simple provider-local settings conversion. D58–D60 define fields and defaults. D68 defines the shared available and preapproved file-tool entries.
- D54/D55 require all locally decidable agreed schema validation at construction, propagated TypeError/ValueError, no substitute object or silent coercion, and diagnostics identifying model/field/rule.
- D56 requires deep immutable event snapshots, including isolation from producer aliases and nested consumer mutation. D61 selects recursive copying/freezing and fresh JSON data conversion. Exact helper/type declarations remain open. New fields/new instances and later hook responses remain possible without approving hooks now.

## Required design work

1. Make the accepted interfaces, event fields, result and statuses precise. Resolve only remaining field meaning, validation, identity and serialization choices needed to build M1.
2. Specify the smallest useful `ExecutionRequest`, settings and permission data. Distinguish available tools, automatic approval and disallowed tools where applicable. State the outcome when a requested setting cannot be guaranteed by an adapter. Use the four accepted settings groups and their defaults. Use D68 for file access and approval scopes. Apply D71 to denial defaults, use D72’s typed bindings inside the invocation under D75, and propagate D73’s error before native startup.
3. Define contract-level error and cleanup promises consistent with D42–D49. Assign harness implementation to M2. Do not claim that M1 has working execution or provider enforcement.
4. For C01/Q12, show Sharon the exact proposed changes to guarded [architecture](../../../architecture.md) and [project structure](../../../project-structure.md) before changing their approved meaning. Native message mapping belongs to execution, while observability has its own telemetry role.
5. Tie every M1 requirement and decision to behavior in [design.md](design.md), meaningful assertions in [test-cases.md](test-cases.md) and a bounded [implementation-plan.md](implementation-plan.md). Show open choices and any necessary scope change explicitly before a lock.

## Decisions to bring to Sharon

Use [D58–D62](../decisions.md#m1-invocation-settings-and-permissions), [D63](../decisions.md#d63--tool-resolution-before-each-agent-starts), [D64](../decisions.md#d64--one-toolrequest-from-settings-to-resolution), and the current M1 action list. Preserve the earlier [seven-part checkpoint](../decisions.md#seven-item-remaining-work-list-reconciled) as history.

Propose concrete minimal choices with reasons and alternatives, one topic at a time. For a new choice, check Claude’s documented behavior, AgentDock and another relevant open-source project first. Show the concrete use case, alternatives with tradeoffs and a recommendation. D70 settles shared path policy and D77 settles whole-file writes. D78 keeps deletion with Stage 05. The next approval covers the exact guarded wording and paths for C01/Q12. Explain a newly discovered contradiction before changing an approval. Detailed paths, meaningful tests, checks and traceability are work for the design agent to prepare; they are not seven new product decisions for Sharon. P13/BC04 blocking hooks and P14 cancellation/control ideas remain proposals. If adding them to M1, use the pending boundary-change process and obtain explicit approval.

## Success criterion for this design PR

A reviewable M1 design, tests and implementation plan that agree on scope, failure behavior, ownership, paths and acceptance evidence. Record the exact approved commit only after Sharon approves these documents. Preserve alternatives and reasons in the Stage 04 decision board. Subsequent implementation is a separately scoped PR. This focused PR targets the Stage Design branch as an explicit user-requested review checkpoint. PR #45 remains the ongoing stage authority and merges last.
