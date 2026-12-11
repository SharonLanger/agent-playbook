# S04.M2 round 03 — independent design-drift review

**Verdict: PASS**

| Item | Review record |
|---|---|
| Role | Independent, read-only design-drift reviewer, GPT-6.2 Sol High |
| Frozen code/test candidate | `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` |
| Previous round candidate | `99b380d1c857a415d3e9312f498d81847c4bfc6d` |
| Implementation base | `dec79885519f3e362f309307113fb7b4b91bbc24`, including merged M1 from #73 |
| Approved contract and handover | `ba43312d2997c24e8002f6e162ad108da01a7a8a` and `546ffa5c56b684d14022ecf20bc317892e102f43` |
| Branch | `stage-04-m2-fake-execution` |

## Scope and checks

Reviewed the complete base-to-candidate change and the round 02-to-03 delta against the pinned M2 design, acceptance cases, implementation plan, stage and milestone decision boards, merged M1 contracts, and repository governance. Rechecked the fake's path preparation and all prior findings. Reviewed lifecycle, callback and session ownership, provider isolation, approved placement, and documentation impact on the frozen candidate. The personal sandbox was excluded.

| Check | Result |
|---|---|
| `git rev-parse HEAD`, `git status --short`, base-to-candidate `git diff --check` | Confirmed the exact candidate, clean checkout and no whitespace errors. |
| From `app/`, `.venv/bin/python --version` and `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | CPython 3.13.5, 201 passed. |
| From the repository root, `python3 designs/atlas/build.py --check` | Passed on the frozen candidate. |
| From `/tmp`, project-venv Python with `-I -B`, an SDK import trap and public-interface probes | Resolved all three new modules to their candidate source paths without provider, CrewAI or observability SDK imports. Replayed DD01, DD02 and DD04. Checked valid normalized absolute and relative directory inputs, process-directory fallback, and finish/caller identity. |

Fresh installed-wheel verification, the full application gate and hosted PR evidence belong to the orchestrator. This review exercised source imports and simulated operations with the locked project environment.

## Findings and disposition

| ID | Severity | Expected and observed behavior | Disposition |
|---|---|---|---|
| DD01 | Medium | Reject a NUL in a raw file scope before normalizing it or starting a session. Independent public probes rechecked malformed availability, approval and denial. The direct resolver and harness invocation raised `ToolResolutionError` with adapter, original declaration and reason. The failed invocations delivered only start. `app/src/agent_playbook/execution/adapters/fake.py:184`; `app/tests/execution/test_fake_preparation.py:490`. | Closed in round 02, reverified in round 03. |
| DD02 | Medium | Reject a normalized file target that is the working directory or one of its ancestors. Independent probes rechecked `docs/..`, the absolute working directory, and `..` with the ancestor explicitly available. Each recorded a failed tool outcome and a normal failed execution result, with finish/caller identity. A valid normalized descendant still succeeded. `app/src/agent_playbook/execution/adapters/fake.py:136`; `app/tests/execution/test_fake_preparation.py:266`. | Closed in round 02, reverified in round 03. |
| DD03 | Advisory | The pinned virtual fixture contract assigns no behavior to conflicting file and directory roles in one scenario. The follow-up records the ambiguity and ownership without amending the acceptance contract. `designs/stages/04-agent-execution/m2-fake-execution/follow-ups.md:3`. | Recorded as F01. No implementation change requested. |
| DD04 | Medium | Reject a malformed configured working-directory string before normalization or preparation can change the policy root. The candidate checks the raw absolute or relative value at fake entry. Independent public probes confirmed that the original absolute NUL case and its relative variant raise a descriptive `ValueError` and deliver only start. Maintained tests verify zero resolution, session starts, releases, mapped messages and tool attempts. Valid roots and normal scope handling continue to work. The M1 `SystemSettings` model remains intact. `app/src/agent_playbook/execution/adapters/fake.py:282`; `app/tests/execution/test_fake_preparation.py:526`. | Closed in round 03. |

No new design-drift finding was identified.

## Scope and documentation

The only round 03 runtime delta is the fake-specific raw working-directory check. The base-to-candidate runtime remains confined to the approved generic harness, fake adapter and fake mapper. The harness does not prepare tools or inspect fake state. The adapter consumes its own invocation-local options, maps scripted native fixtures and awaits callbacks in order. Cleanup and exception handling remain in the adapter, and finish stays tied to normal return. The merged M1 shared contracts and guarded baselines are intact.

The package and test responsibility notes describe the new internals. The diff adds no supported command, configuration surface, installation behavior or maintained user workflow requiring an `app/docs/` update. Milestone reports and F01 remain in the design workspace and the Atlas candidate check passed. The unmerged milestone remains in review, with native behavior still assigned to Stage 05.
