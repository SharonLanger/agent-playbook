# S04.M2 round 04 — independent design-drift review

**Verdict: PASS**

| Item | Review record |
|---|---|
| Role | Independent, read-only design-drift reviewer, GPT-6.2 Sol High |
| Frozen code/test candidate | `27b578cea66e4426882ec400b31891550e821e37` |
| Previously published head | `2e1113b41b9637b3e8fd4b8de05030ca669bfbd2` |
| Previously reviewed runtime | `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` |
| Implementation base | `dec79885519f3e362f309307113fb7b4b91bbc24`, including merged M1 |
| Approved design | `ba43312d2997c24e8002f6e162ad108da01a7a8a` |
| Branch and correction approval | `stage-04-m2-fake-execution`, existing draft #76. Sharon's continuation message and exact correction are recorded in `designs/stages/04-agent-execution/m2-fake-execution/reviews/status.md:45`. |

## Scope and checks

Reviewed the fake-only directory-target correction, the two candidate comparisons, and the resulting implementation against the approved M2 path, mapper, return and callback contracts. Rechecked prior design findings and verified the previously published application tree matches the round 03 reviewed application tree. The personal sandbox was excluded.

| Check | Result |
|---|---|
| `git rev-parse HEAD`, `git status --short`, prior runtime versus published application comparison, and base-to-candidate `git diff --check` | Verified the exact frozen SHA and a clean checkout. The prior runtime matches the published application tree. The new diff contains no whitespace errors. |
| From `app/`, `.venv/bin/python --version` and `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | CPython 3.13.5, 213 passed. |
| From the repository root, `python3 designs/atlas/build.py --check` | Passed on the frozen candidate. |
| From `/tmp`, project-venv Python with `-I -B`, public-interface probes and filesystem traps | All nine literal directory cases failed as required. All three tools passed normalized file controls and blocked the out-of-scope control. Extensionless filenames and filenames ending with two dots remained usable. The path-kind, read and write traps recorded zero attempts. DD01, DD02 and DD04 were rechecked. |

The traps covered ordinary file open, access, stat and directory lookup entry points on Python's builtins, `io`, `os` and `Path`, including `Path.resolve`, `is_file` and `is_dir`. The review exercised source modules in the locked Python environment. The orchestrator maintains full application, installed-wheel and hosted evidence.

## Findings and disposition

| ID | Severity | Expected and observed behavior | Disposition |
|---|---|---|---|
| DD05 | Medium | Final design review found that `docs/`, `docs/.` and `docs/sub/..` could lose their directory spelling under normalization and be treated as successful file actions. The corrected fake checks the raw terminal path component for an empty basename or an exact dot component and then uses the existing lexical normalization for scope. Independent one-action runs under `/repo` with scope `docs/` preserved the original input and tool name, delivered one failed result with the same `call-1` ID, and awaited finish with the same failed `ExecutionResult` that the caller received. All nine read/edit/write combinations used matching preapproval for edits and writes. `docs/sub/../guide.md` succeeded and `docs/../outside.md` failed for each tool under that scope. `docs/README` and `docs/guide..` also succeeded, distinguishing component syntax from extension guesses. `app/src/agent_playbook/execution/adapters/fake.py:135`; `app/tests/execution/test_fake_preparation.py:290` and `:313`; pairing and finish helpers at `app/tests/execution/fake_support.py:148` and `:164`. | Closed. |
| DD01 | Medium | Direct fake resolution and run-time preparation reject a NUL-bearing scope before normalization. Independent public probes confirmed rejection in availability, preapproval and denial groups. The direct error identified the original declaration and the failed runs delivered only start. `app/src/agent_playbook/execution/adapters/fake.py:186`. | Closed in round 02, reverified. |
| DD02 | Medium | File actions to the working directory or its known ancestors fail even when the ancestor scope would permit a file. The independent probes rechecked the normalized relative root, the absolute root and the explicitly available ancestor. Each retained the normal failed result and finish identity. `app/src/agent_playbook/execution/adapters/fake.py:138`. | Closed in round 02, reverified. |
| DD03 | Advisory | The new classification uses directory syntax in the action itself and adds no virtual file-kind registry or inference from other actions. The conflicting-fixture question and Stage 05 native responsibilities remain as recorded in `designs/stages/04-agent-execution/m2-fake-execution/follow-ups.md:3`. | F01 unchanged. |
| DD04 | Medium | A raw absolute or relative working directory containing NUL still raises `ValueError` before normalization and delivers only start. Independent probes exercised both variants. `app/src/agent_playbook/execution/adapters/fake.py:284`. | Closed in round 03, reverified. |

No new design-drift finding requires a change. The runtime diff is confined to the fake's path predicate. The harness, mapper, M1, F01, prior reports and guarded files have no delta. The package's public documentation assessment still applies because the correction affects an internal virtual execution path. This review requests no round 05.
