# Repository reconciliation and implementation gates

> **DO NOT MERGE PR #45 — MERGE LAST, AFTER ALL STAGE 04 IMPLEMENTATION PRs.** This is the ongoing design workspace. Keep it open through every milestone; reconcile final documentation after the entire Stage 04 implementation is accepted and merged, then merge this PR only with Sharon's explicit final authorization. Individual design/milestone approval does not authorize merging it.

Status: **RU01 and RU02 applied for M1. RU04 records the approved M1, M2 and M3 baselines. Implementation acceptance and later integration have their own gates.**

[Start here](README.md) · [Milestone boundaries](milestone-plan.md) · [Decision board](decisions.md)

## Current scope

D52 sets the stage-local default. [D53](decisions.md#shared-navigation-exception) identifies shared navigation. After the M1 audit Sharon requested correction of the findings on #45. This update records the approved baseline in the guarded register, clarifies the existing workflow/role boundary in the architecture, corrects the execution package README and refreshes the generated Atlas for this revision. The [stage index](README.md#canonical-milestone-and-readiness-index) records milestone status.

## Original change record

**Objective and authorization:** Sharon requested the permanent draft design PR and explicit milestone boundaries with plan-first consistency checks. D27–D32 capture the scope. Existing D02–D26 govern role/provider separation, three ABCs, owned shared events, autonomous execution and minimal reuse.

**Placement:** repository → `designs/` → permanent stage planning → `04-agent-execution/`. Inputs are the revision-12 working records, original reconstructed handover, subsequent discussion, canonical main design and PR #43's organization. Outputs are the active spec/board, draft milestone plan and retained evidence. This documentation package does not establish runtime component ownership ahead of canonical reconciliation.

**Authorities consulted:** root/designs instructions, design contract, guarded register, charter, principles, architecture, structure, roadmap, progress and active Stage 02 architecture/milestones at main `d12b5fc2867d3646b6fab2eb71f1447ff177d8c1`. Relevant [execution exploration](../../explorations/agent-execution/README.md) retains earlier Protocol/iterator, richer schema and folder alternatives. Current discussion accepts separate ABCs/callbacks instead; other exploratory features are not adopted.

## Proposed guarded amendments for C01 and Q12

**Approved and applied in [PR #72](https://github.com/SharonLanger/agent-playbook/pull/72), 2026-12-03.** Sharon approved the two logical amendments below and directed that this milestone design PR carry them into the Stage 04 design branch. The original proposal reconciled exploratory wording in the architecture with the agreed execution boundary, and supplied the missing application-role entry in the structure table. Sharon approved the M1 design, tests and plan at [915e5228](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) and accepted [#73](https://github.com/SharonLanger/agent-playbook/pull/73), merged into `main` at [0cb2184e](https://github.com/SharonLanger/agent-playbook/commit/0cb2184ecf5ea2a71158321d48c54214394c1fae).

| Guarded file and section | Proposed logical change |
|---|---|
| [Architecture](../../architecture.md#system-structure), component table and agent step in “Execution and failure flow” | Add application roles as consumers of typed execution events. State that the execution adapter starts the native session, consumes messages from the provider-owned loop, uses its mapper to turn native messages into shared content/tool events and awaits the supplied callback. The harness owns local start/finish notifications around the adapter call. CrewAI retains workflow routing and state. |
| [Architecture](../../architecture.md#maintained-views-and-exploratory-boundaries), status of event mapping | Promote execution-owned mapping and typed role delivery from exploration to approved design. In “State, sessions and observation”, assign execution evidence to execution and traces, logs and telemetry export to observability. Role delivery works with telemetry disabled. Keep the five-event schema in the stage specification and the native tracing integration at its existing boundaries. |
| [Project structure](../../project-structure.md#runtime-components), component table and dependency rules | Add the planned `agents/` owner for application roles, with `agents/agent.py` for the Agent ABC. Within `execution/contracts/`, place the adapter ABC in `execution_adapter.py`, the mapper ABC in `event_mapper.py`, and the async callback type in `event_handler.py`. Put the shared event, request and result types in `execution/{events,request,result}.py`. Place the aggregate and its D58 groups in `execution/{settings,model_settings,system_settings,tool_settings,permissions}.py`. Roles depend on shared contracts and data. Concrete native message types and mappings belong under `execution/adapters/<provider>/`. Observability owns telemetry integrations. Label these as design targets. |
| [Project structure](../../project-structure.md#runtime-components), timing of later components | Identify `execution/harness.py` and the fake adapter under `execution/adapters/` as M2 targets, the standalone demo under `agents/demo/` as M3, CrewAI integration as M4 and native adapters as Stage 05. Concrete demo helper files remain an M3 design choice. |

For example, a native tool-use message becomes a Playbook `ToolCallObserved` before the reviewer receives it. Putting the mapper in observability would give telemetry and role delivery a common conversion point, but would make role execution depend on telemetry or duplicate conversion when telemetry is disabled. Execution ownership keeps the reviewer standalone. Claude’s SDK distinguishes tool-use and tool-result blocks, AgentDock gives event translation to its provider adapters, and the OpenAI Agents SDK exposes higher-level tool events on the execution stream. [Claude SDK](https://code.claude.com/docs/en/agent-sdk/python) · [AgentDock](https://docs.agdc.dev/developer/agent-adapters) · [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/streaming/)

## Before locking or implementing a milestone

| ID | Affected authority / surface | Proposed logical reconciliation | Gate / status |
|---|---|---|---|
| RU01 | [Architecture](../../architecture.md) | Explain execution-owned native-message normalization versus telemetry projection; identify role, harness, mapper and callback ownership while preserving native loop/CrewAI boundaries. Use the native tracing boundary on current main. | Applied for S04.M1 with Sharon’s approval in #72. C01/Q12 resolved. |
| RU02 | [Project structure](../../project-structure.md) | Add the agreed roles boundary, three separate behavioral-contract files, owned execution data/harness/fake and later native integrations. Resolve first-demo/helper paths without generating speculative folders. | Applied for S04.M1 with Sharon’s approval in #72. Q34 on demo helper placement remains for M3. |
| RU03 | [Charter](../../charter.md), [principles](../../principles.md), [roadmap](../../roadmap.md) | Before implementation lock, review how this proposed foundation-first allocation fits future-stage/current-stage and learning sequence rules. Draft planning itself does not alter these rules. Native work must still respect the agreed learning prerequisites unless deliberately changed. | The merged roadmap records the Stage 04 sequencing exception. Check the actual milestone dependencies before lock. |
| RU04 | [Guarded register](../../governance/guarded-files.md) and milestone design | Once a concrete milestone baseline is approved/locked, register its guarded authority with approval evidence. Protection already follows explicitly approved content even if omitted from the register. | Applied to the three approved documents for [M1 at `915e5228`](../../governance/guarded-files.md#s04m1-approved-baseline--2026-12-03) and [M2 at `ba43312d`](../../governance/guarded-files.md#s04m2-approved-baseline--2026-12-11). [M3 at `d6c37c94`](../../governance/guarded-files.md#s04m3-approved-baseline--2026-12-14) records the next approved design, test cases and implementation plan. Later milestones need separate approval. |
| RU05 | [Merged Stage 02 workflow/context package](../02-langfuse/m4-workflow-integration/README.md) | Re-read actual context fields, constructor propagation and correlation requirements before integration. Decide standalone-agent context use; retain execution ownership of adapter/session lifetime. | Q09/Q35; no context implementation or copying of draft schema in this PR. |
| RU06 | Logging/observability owner | Define how normalized execution evidence is observed and recorded, failure/redaction policy, correlation and acceptance. No tracing broker or execution-owned logging backend. | Q17/Q38 remain open. D12's product requirement is not fulfilled by a fake/test recorder. |
| RU07 | Existing application assembly/configuration/workflow contract | During S04.M4 detail, specify only needed construction, selected YAML data, role invocation and sync/async boundary. Preserve validation/lifecycle and CrewAI scheduling. | Not a prerequisite to designing isolated M1 data; required before workflow implementation. |
| RU08 | Official app/docs, checks and release inputs | Publish supported commands/configuration only with working implementation. Use maintained independent test fixtures, standard quality gates and applicable release checks. | No current public-guide impact: this PR changes no supported behavior, commands, defaults, installation or output. |
| RU09 | Progress, navigation and Atlas | Add Stage 04 navigation in `designs/README.md`, `designs/explorations/README.md`, `designs/atlas/README.md` and `designs/atlas/catalog.json`. Record milestone status in the stage README. | D53 records the original regeneration assignment. The audit correction refreshes the generated HTML for this revision. Project-wide progress remains separately owned. |
| RU10 | Native integration | Select/reverify SDK/runtime versions, licensing if code/dependencies are reused, native mapping/capability evidence, permission enforcement and lifecycle acceptance. | Later design, separate from fake contract acceptance; no dependency adopted here. |

No unresolved item in this table prevents **creating the draft planning PR**. Items become blocking at their named design/implementation gate. No author may resolve a conflict by simply relabeling an exploration as approved.

## Principle-by-principle assessment

| Principle | Evidence / applicability in this PR |
|---|---|
| 1 Explicit approvals | D31 permits documentation PR; guarded meaning and roadmap unchanged; RU01–RU04 name future approvals. |
| 2 Security | No credentials, live provider invocation or sensitive native traces added. Future diagnostic/permission scope remains explicit. |
| 3 No design drift | Full active spec/board reading and D32's plan-first pending-change process; C01 retained. |
| 4 Learning first | Bounded milestones with future design, approval, implementation, checks and findings; no skipped implementation gate. |
| 5 Isolated integrations | D02/D03/D04/D22/D26 keep provider types/loops inside integrations and common contracts independent. |
| 6 External configuration | No new loader or hard-coded credentials/settings; schema remains a detailed-design question. |
| 7 Reproducible quality gates | Documentation/Atlas/source checks now. Application gates apply when code changes; no new dependencies or CI. |
| 8 Evidence over claims | Baseline and PR #43 heads recorded; fake/native limitations retained; verification reported separately. |
| 9 Incremental scope | Parallel draft planning requested; stage activation/implementation commitments await deliberate review. The merged roadmap records the Stage 04 exception. |
| 10 Local-first | Deterministic offline foundation planned; no assertion that later live model calls are offline. |
| 11 No silent migration | Historical sandbox unchanged; original working records retained byte-for-byte. |
| 12 Traceability | Requirement, decision, question, milestone and boundary-change IDs with a permanent entry point. |
| 13 Personal sandbox isolation | No access or changes to personal examples; future maintained fixtures must be independent. |
| 14 Official documentation | No supported behavior change; public docs unchanged for that concrete reason. Future working demo requires public instructions. |
| 15 Honest status | Accepted discussion choices distinguished from pending schema/acceptance details, implementation, verification, acceptance and merge. |

## Review checklist

- Preserve all original D01–D26, Q00–Q34, proposals, corrections and source snapshots; active amendments must state reasons.
- Confirm D27–D32 match direct discussion scope and do not turn the four detailed draft milestones or P01 into approved schemas.
- Check that every milestone declares inputs, exclusions, dependencies and exit limits.
- Check a proposed scope change must be recorded in the plan **before** decisions/specification are amended, without treating that proposal as authorization.
- Verify roadmap, all guarded files, app source/tests/settings/dependencies and historical sandbox are untouched.
- Verify that the PR diff is limited to Stage 04 and its explicitly approved exceptions, including after integrating a newer main.
- Record checks for the exact candidate. Do not merge this PR or begin implementation without the corresponding user instruction.

## PR #45 final merge gate — D33

Keep PR #45 open as the ongoing design workspace. After every Stage 04 implementation milestone has its required evidence/acceptance and its implementation PR is merged, reconcile all current records against main, preserve decision history, resolve remaining draft status/conflicts and run documentation/Atlas checks. Only then is PR #45 eligible for Sharon's explicit final merge instruction. Do not merge it merely to make a milestone design available to an implementation branch; reference the approved contract from that focused PR by immutable commit link. No merge happens automatically.

## Main integration and remaining gates — revision 19

Main fefe4cc1065642b710a018ecb1088ececde852db supplies the approved Stage 04 sequencing exception and reusable governance; older sequencing-unresolved entries above are historical. Preserve its charter, principles, architecture, structure, guard register and other-stage files exactly. C01/Q12 is not resolved by main integration: M1 design must present execution-event versus observability ownership and agents/ placement amendments before implementation lock. No such guarded change is made here. Stage Design naming/readiness table and progressive milestone planning are applied within this package.
