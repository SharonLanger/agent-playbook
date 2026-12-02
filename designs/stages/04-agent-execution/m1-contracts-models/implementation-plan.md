# S04.M1 implementation plan — draft, no handoff

**Entry gate:** Sharon approves the same pinned revision of [design.md](design.md), [test-cases.md](test-cases.md) and this plan after the open choices and any guarded amendments are resolved. The exact approval reference and SHA are pending.

## Decision baseline before implementation planning

Use [D58–D62](../decisions.md#m1-invocation-settings-and-permissions) with D24–D49 and D54–D56. Complete the scoped permission representation and model-resolver declaration before implementation. See [provider acceptance](../research/README.md#unattended-filesystem-scenario) for the boundary between representation and native guarantees.

## Planned work order

1. Confirm current main and Stage 04 records, actual package/import locations and guarded ownership changes. Present any needed architecture or structure amendment before implementation.
2. Implement the three separate abstract behavioral contracts and the callback type. Include the session-independent D63 tool resolver on ExecutionAdapter, alongside run. Keep provider-specific types inside eventual adapters.
3. Implement the five frozen event models/union, result/status types and the approved request/settings/permission data. Apply D54 construction-time validation for all agreed constraints decidable from supplied data, including nested values and agreed cross-field rules. Invalid construction raises to the caller with no silent coercion or substitute object. Use D55 TypeError/ValueError with model/field/rule diagnostics; follow D58–D62 for grouped settings, result constraints, immutable mappings/tuples and fresh JSON conversion, finalizing exact helper types in design before coding; do not invent provider checks or a tool/policy contradiction engine. Preserve frozen event/result dataclasses. Apply D56 nested event snapshot isolation and immutability, preserving valid JSON meaning and detaching producer-owned mutable containers. Keep any helper limited to agreed data shapes; no generic framework, hook contract or native SDK.
4. Add focused contract tests for the [acceptance cases](test-cases.md) in maintained `app/tests/`. M1-T04 covers D65 ID validation, verbatim preservation and nullable call identity. M1-T05/T08/T09 exercise direct construction, valid/invalid nested data and propagation to the caller; use the completed field/exception matrix from the approved design. M1-T10/T11 verify producer-alias isolation and consumer mutation rejection at multiple nesting levels. Use M1-T12–T15 for defaults, scoped data, JSON conversion and result invariants. M1-T13 covers D67's omitted versus explicit empty read configuration. M1-T14 covers D66 at the event constructor. Provider fixtures later exercise tuple-to-list conversion in their mapper. Use M1-T16 for the required resolver and its supported/unsupported request cases. Use M1-T17 for the frozen ToolRequest shared by ToolSettings and the resolver. M2 exercises the per-agent gate with the fake. Verify types with the repository's normal static checker. Keep stream delivery/cleanup and fake integration for M2.
5. Run the required local quality gate and document the actual revision and results, including anything blocked. Open a separate focused implementation PR against main, including the approved design commit link.

## Handoff and review

Once approved, freeze the governing documents and pin their full SHA for the implementer. An orchestrator assigns one coder and two independent reviewers for design drift and test gaps at the same implementation candidate SHA. Preserve reports for each used round and the three-round limit under [handover rules](../../../governance/codex-handover-rules.md). The design session then reviews the actual candidate for Sharon. Technical verification, Sharon's acceptance and implementation merge remain separate. If a new requirement arises during implementation, record it as a follow-up or explicitly pause and approve a new baseline.

**Not started:** no source files, executable tests, dependencies or runtime fixtures are created by this design PR. Exact Python model shapes, paths and test commands remain subject to the M1 design review.
