# S04.M1 implementation plan — review candidate

## Entry and freeze

The implementation package is this [design](design.md), [acceptance cases](test-cases.md), plan and the D24–D78 decisions they cite. Sharon approves the exact revision before implementation and resolves the M1 execution ownership and placement in C01/Q12. Her approval reference and the full candidate SHA belong in the outgoing handoff. This page records a candidate, not a start instruction.

At preparation, main was `d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7` and the stage PR #45 head was `b9d912fa5a8e984885d1808147cdb10297575ed5`. Refresh main before branching and record its actual SHA. Base the separate implementation PR on main and target main. Read the design from the pinned #72 commit. Both draft design PRs stay open. While implementation is active, use the [freeze and follow-up procedure](../../../governance/codex-handover-rules.md#freeze-while-implementation-is-active). Documentation work in parallel must reflect the same approved contract and locations.

## Implementation steps

1. **Confirm scope and dependency direction.** Compare the pinned [module map](design.md#modules-and-public-types) and the approved ownership decision with current main. Paths below are under `app/src/agent_playbook/`; maintained tests are under `app/tests/`. Add package initializers where needed. Depend only on the Python standard library in the M1 modules. Role modules can import shared contracts and event data; the execution contracts stay independent of roles, workflows, observability and native SDKs.
2. **Implement data.** Add the model, system, tool and permission groups in the four owner modules, aggregate them in `execution/settings.py`, and implement `execution/request.py` and `execution/result.py`. Validate all declared fields at construction, preserve nullable/default/empty distinctions, and use fresh nested defaults. Put the five event classes, immutable JSON payloads, fixed tags, union and export in `execution/events.py`. Apply the constructor table and diagnostic rules. Use a recursion-path cycle check and defensive copying before exposing read-only mappings.
3. **Implement the ABCs and callback.** Create `agents/agent.py` and the three files under `execution/contracts/` in the module map. Include the adapter’s typed binding and shared resolution error. Keep native bindings confined to concrete adapters. Limit concrete behavior in this PR to test stubs. D42–D49, D62 and D75–D77 guide the future harness and native adapters.
4. **Verify the contract.** Implement the M1 portions of M1-T01–T19. Files under `app/tests/execution/` are `test_contracts.py` (ABCs, callbacks, type compatibility, standalone dependency check), `test_events.py` (tags, payload validation, snapshot and export), `test_result.py` and `test_settings.py` (including request and permissions). Cross-cutting cases may reuse those fixtures. Run the pinned Pyright checker against positive calls and isolated invalid examples; keep deliberate typing errors outside normal successful source collection, and assert their diagnostic locations. Exercise M1-T16 and M1-T18 with small typed stubs. Reserve harness sequencing, concurrent native startup, native permission effectiveness and actual tool effects for their assigned milestones.
5. **Run the repository gates and record results.** From `app/` in the bootstrapped checkout, run `.venv/bin/python -m pytest -q tests/execution` and `.venv/bin/agent-playbook check`. From the repository root run `python3 designs/atlas/build.py --check`. For the main-targeting PR, follow `.github/workflows/pr-quality.yml` on the implementation base, including its clean build/installed-wheel verification in a temporary output directory. Report versions, commands, candidate SHA, outcomes and any upstream failure separately. Assess maintained docs against the actual new importable API; M1 adds no CLI command. Open the implementation PR as a draft with the approved design reference.

## Requirements to acceptance

| Requirement and governing decisions | M1 behavior | M1 cases | Steps |
|---|---|---|---|
| G1/G2/G3/G8, D24–D26/D63/D72/D73/D75/D76 | Three abstract contracts, typed callback, ordered mapper return, typed per-tool binding, single invocation, portable model settings | M1-T01/T02/T07/T16/T18 | 1, 3, 4 |
| G1/G5/G7, D34/D36–D38/D42/D61/D65 | Five distinct events, stable tags and local IDs, honest missing evidence, result status and identity | M1-T03/T04/T15 | 2, 4 |
| G7, D54–D56/D61/D66 | Immediate typed errors, deep immutable JSON snapshots, fresh export | M1-T05/T08/T09/T10/T11/T14 | 2, 4 |
| G5/G9, D16–D18/D58–D60/D63/D64/D68–D73/D75–D78 | Default, empty and explicit settings; available/preapproved/denied scopes; reusable request types; write grant; deferred deletion | M1-T06/T12/T13/T16/T17/T18/T19 | 2–4 |
| G4/G6/G10, D27/D39–D41/D51–D53 | Isolated contracts, named evidence and approval boundaries; provider, role and workflow integrations stay with later milestones | M1-T07 and package/scope review | 1, 4, 5 |

D42–D49/D62 failure sequence, cleanup notes, cancellation propagation and result reuse across the harness are M2 obligations. G9’s execution-event logging and D51’s real coder/reviewer outcome need later integration. The tests label each follow-through case by its owning milestone.

## Review and return

The originating design session gives Sharon one complete copyable prompt after the lock, following [handover rules](../../../governance/codex-handover-rules.md). Implementation uses one Sol coder and two independent Sol reviewers as specified there. Both reviewers inspect the same frozen candidate. Store status and per-round implementation, design-drift, test-gap and orchestrator reports under `designs/stages/04-agent-execution/m1-contracts-models/reviews/` on the implementation PR. Record every M1 ID’s test location, assertions and result; distinguish later-stage scenarios. Stop after three rounds if findings remain. The design session performs the final review on return. Merge requires Sharon’s separate authorization.
