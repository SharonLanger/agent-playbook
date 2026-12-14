# Agent execution foundation — start here

> **DO NOT MERGE PR #45 — MERGE LAST, AFTER ALL STAGE 04 IMPLEMENTATION PRs.** This is the ongoing design workspace. Keep it open through every milestone; reconcile final documentation after the entire Stage 04 implementation is accepted and merged, then merge this PR only with Sharon's explicit final authorization. Individual design/milestone approval does not authorize merging it.

Updated: 2026-12-11 · Working records revision 57
Status: **M1 and M2 are accepted and merged on `main`. Sharon approved the M3 design in [#77](https://github.com/SharonLanger/agent-playbook/pull/77).** [#74](https://github.com/SharonLanger/agent-playbook/pull/74) carries M2’s design into the [Stage 04 workspace, #45](https://github.com/SharonLanger/agent-playbook/pull/45).

This is the permanent Stage 04 design workspace on `docs/agent-execution-foundation-planning`. Focused milestone design PRs target this branch. Implementation PRs target `main`. Sharon approved the M1 design, tests and plan at [915e5228](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) and accepted [#73](https://github.com/SharonLanger/agent-playbook/pull/73), merged into `main` at [0cb2184e](https://github.com/SharonLanger/agent-playbook/commit/0cb2184ecf5ea2a71158321d48c54214394c1fae). The [navigation exception](decisions.md#shared-navigation-exception) and the four milestone boundaries remain in effect.

## Read in this order

1. Follow [stage working method](https://github.com/SharonLanger/agent-playbook/blob/dec79885519f3e362f309307113fb7b4b91bbc24/designs/governance/stage-milestone-workflow.md) and [Codex handover rules](https://github.com/SharonLanger/agent-playbook/blob/dec79885519f3e362f309307113fb7b4b91bbc24/designs/governance/codex-handover-rules.md), plus [design instructions](../../AGENTS.md), the [design contract](../../governance/design-contract.md) and [guarded-file register](../../governance/guarded-files.md). Check [progress](../../progress.md), [roadmap](../../roadmap.md), charter, principles, architecture and structure as required there.
2. Read the complete [specification](specifications.md): current accepted requirements, desired layout and explicit open questions.
3. Read the [stage board](decisions.md) and the [accepted M2 board](m2-fake-execution/decisions.md) for approvals, alternatives, objections, corrections, research evidence and unresolved questions. **Approved in discussion** is different from **canonical milestone approved/locked**.
4. Read [milestone-plan.md](milestone-plan.md): bounded checkpoints, prerequisites, exclusions, proposed acceptance and the mandatory plan-first change log.
5. Read [history](history/README.md) for provenance and the subsequent discussion. Original records remain exact snapshots. They do not compete with the active specification/board.
6. Consult [research references](research/README.md) when designing mappings, settings and capabilities.
7. Check [repository-updates.md](repository-updates.md) before an implementation lock, scope change or review-ready claim. [verification.md](verification.md) records this documentation PR's evidence.

## What the package establishes

The accepted architecture direction is small: application agent roles, an injected common wrapper, a provider execution adapter, a native-to-shared event mapper and one typed asynchronous callback. The three ABCs are Agent, ExecutionAdapter and EventMapper. EventHandler is a callable signature. The native runtime keeps its model/tool loop; CrewAI keeps workflow scheduling.

## Canonical milestone and readiness index

The M1 and M2 implementations are on `main`. Their approved designs are tracked on this stage branch. M3 can use the merged execution path. The [M2 acceptance record](m2-fake-execution/README.md#milestone-status) links the production modules, tests and remaining advisory.

| Milestone / bounded outcome | Design readiness and approval | Implementation PR | Review evidence | Acceptance / merge |
|---|---|---|---|---|
| S04.M1 — three ABCs, callback, event/request/result/settings/permission data | Approved at [915e5228](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) in [#72](https://github.com/SharonLanger/agent-playbook/pull/72) | [#73](https://github.com/SharonLanger/agent-playbook/pull/73) | [Review reports](https://github.com/SharonLanger/agent-playbook/blob/9787e1f860ea8837a746e97804e59d8eb6121d97/designs/stages/04-agent-execution/m1-contracts-models/reviews/status.md). Final review passed in round 3 | Sharon accepted. Merged at [0cb2184e](https://github.com/SharonLanger/agent-playbook/commit/0cb2184ecf5ea2a71158321d48c54214394c1fae) |
| S04.M2 — harness and deterministic fake adapter/mapper | [Approved at ba43312d](https://github.com/SharonLanger/agent-playbook/commit/ba43312d2997c24e8002f6e162ad108da01a7a8a) in [#74](https://github.com/SharonLanger/agent-playbook/pull/74) | [#76](https://github.com/SharonLanger/agent-playbook/pull/76) | Both reviewers passed round five. [Final evidence](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/reviews/status.md) | Sharon accepted. Merged at [4a199732](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) |
| S04.M3 — standalone DemoAgent with task/result and handler | [Approved at d6c37c94](https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent) in [#77](https://github.com/SharonLanger/agent-playbook/pull/77) | [#78](https://github.com/SharonLanger/agent-playbook/pull/78), open draft to main | [Final design review passed](m3-demo-agent/reviews/final-design-review.md). Published-head macOS release passed. | Awaiting Sharon’s acceptance and merge authorization |
| S04.M4 — one maintained CrewAI integration | Boundary approved; detailed design waits for M3 invocation plus current workflow/context compatibility; implementation requires accepted/merged M3 and concrete external prerequisites | Not opened | None | Pending / unmerged |

[Milestone plan](milestone-plan.md#design-progression-and-readiness--d40d41) owns the detailed inclusions/exclusions, gates and question sequence. M1–M3 require no context/tracing/workflow. M4 does not wait for all of Stage 02/03, only actual dependencies. Real SDKs/adapters and coder/reviewer roles stay Stage 05; no tracing/logging subsystem is added.

The [M1 package](m1-contracts-models/README.md) and [M2 package](m2-fake-execution/README.md) record their approvals and implementation evidence. M3 and M4 use `m3-demo-agent/` and `m4-workflow-integration/` when each enters detailed design. When detailed design starts, each milestone has a README, decision board, design, test cases and implementation plan. Its board owns milestone-only choices and links to the shared decisions that govern its work. The shared requirements remain in [specifications.md](specifications.md).

## Required working rules

- Before every substantive iteration, read the full current specification, stage board, active milestone board and milestone plan. Use stable IDs; do not infer approvals from examples, research or this README.
- A milestone boundary change starts as a **Pending delta in the milestone plan**. Check every affected decision/specification and prerequisite. Surface contradictions before changing agreed meaning.
- Once authorized, update the effective boundary, decision history, specification and affected milestone design/acceptance documents together. Preserve the old reason and the new approval. Do not change code first and rewrite the plan afterward.
- Keep proposed, accepted discussion choice, approved/locked design, implemented, verified, user-accepted and merged distinct. Recording an idea is not approval; opening this PR is not approval to merge or implement it.
- Detailed milestone designs must identify their exact baseline, in/out scope, contracts/placement, requirement/decision IDs, dependencies, open blockers, acceptance cases and next-agent instructions. Update each draft milestone’s design, tests and implementation plan together as choices are resolved.
- Obtain scoped approval for further guarded edits. Sharon approved the M1 ownership and placement amendments in [RU01/RU02](repository-updates.md#proposed-guarded-amendments-for-c01-and-q12).
- Read only maintained source/tests needed for the task. Personal examples remain excluded. Do not create a separate event bus, tracing broker, generic framework, context model or permission engine to fill a deferred dependency.
- At implementation handoff, pin the approved design, test cases, plan and both applicable decision boards. Freeze that contract. The design-drift and test-gap reviewers review the same candidate SHA in each round. Keep their evidence under the milestone and follow the three-round limit in the [handover rules](https://github.com/SharonLanger/agent-playbook/blob/dec79885519f3e362f309307113fb7b4b91bbc24/designs/governance/codex-handover-rules.md). The design session records its final review before user acceptance and merge.
- After meaningful progress, update these records and actual status/check evidence. This is an iteration rule, not an unattended scheduled task.

<a id="next-step"></a>

## Next step in M3

Review the [M3 final verdict](m3-demo-agent/reviews/final-design-review.md) and [implementation PR #78](https://github.com/SharonLanger/agent-playbook/pull/78) for acceptance. Any merge requires Sharon’s explicit instruction.

Stage 02 context and tracing, Stage 03 orchestration and the logging refactor have merged. For M4, check the [actual workflow integration](../02-langfuse/m4-workflow-integration/README.md) against M3’s invocation contract. The [progress record](../../progress.md) links the merged evidence.

## Approved parallel-work gates

D39 requires independent progress without placeholder context. D40 accepts BC03 in the milestone plan: M1–M3 standalone and M4 gated on concrete merged/compatible workflow/context contracts. Whole Stage 02/03 completion is not a blanket prerequisite. Existing context has for_agent; a separate AgentContext remains exploratory. Boundaries are approved; no runtime implementation starts before its milestone design/test/plan is approved and pinned.

While an implementation handoff is active, freeze its governing milestone and shared contract files; capture new issues separately as follow-ups under the merged Codex rules. The originating design session completed final review of M3. Sharon’s acceptance is pending.

Current discussion: P13/BC04 evaluates a narrow runtime-control hook alongside observation events. Scope change is pending; review before adding hook contracts or M2 acceptance.

Product target (D50/D51): replaceable execution supporting a real coder/reviewer workflow after native integration. P14 records the reference comparison and proposed control/data boundaries; current Stage 04 deliverables and pending BC04 status remain unchanged.
