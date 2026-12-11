# S04.M2 round 05 — independent design-drift review

**Verdict: PASS**

| Item | Review record |
|---|---|
| Role | Independent, read-only design-drift reviewer, GPT-6.2 Sol High |
| Frozen code/test candidate | `d4347d072229be22445ea3ae3bb152fbae491478` |
| Previously published head | `d34db6e5992dfa3ad32c4250fd96851f5c1e2856` |
| Previously reviewed runtime | `27b578cea66e4426882ec400b31891550e821e37` |
| Implementation base | `dec79885519f3e362f309307113fb7b4b91bbc24`, including merged M1 |
| Approved design | `ba43312d2997c24e8002f6e162ad108da01a7a8a` |
| Branch and correction approval | `stage-04-m2-fake-execution`, draft #76. Sharon's authorization and correction scope are recorded in `designs/stages/04-agent-execution/m2-fake-execution/reviews/status.md:68`. |

## Scope and evidence

Before inspecting the candidate, I recorded [independent design expectations](design-expectations.md) from the frozen Stage 04 specification, D68–D71, D75 and M2 design. The review compared the candidate with both the round 04 runtime and published head, then exercised the ordinary harness and fake against the independently derived outcomes. The personal sandbox was excluded.

| Check | Result |
|---|---|
| `git rev-parse HEAD`, `git status --short`, `git diff --quiet` on the previously published versus reviewed application trees, and base-to-candidate `git diff --check` | Exact frozen candidate, clean checkout and no whitespace errors. The prior application trees match. |
| From `app/`, `.venv/bin/python --version` and `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | CPython 3.13.5, 231 passed. |
| From the repository root, `python3 designs/atlas/build.py --check` | Passed on the frozen candidate. |
| From `/tmp`, project-venv Python with `-I -B`, public-harness probes and filesystem traps | All expected action, policy and overlap outcomes passed. The fake resolved to the candidate source path. The traps recorded zero file-access or path-kind lookups. DD01, DD02, DD04 and DD05 were rechecked. |

The isolated probes instrumented open, stat, access and directory lookup entry points in `builtins`, `io`, `os` and `pathlib.Path`, including `Path.resolve`, `is_file` and `is_dir`. The review exercised source imports. The orchestrator records the full application gate, installed-wheel verification and hosted PR evidence.

## Findings and disposition

### DD06 — A permission declaration can identify a directory under equivalent path spellings

**Severity: medium. Disposition: closed.**

The action aliases `docs`, `./docs` and `/repo/docs` must fail for all three file tools when `docs/` is a declared recursive scope in the `/repo` invocation. Descendant files can still be operated on when the policy permits. The implementation records explicit directory spelling before normalization, prepares each rule under its original policy category, and derives an immutable set of directory paths in the newly created session. The action check uses equality or ancestry of confirmed directory paths before evaluating access to a usable file target. [Approved Stage 04 file scope and denials](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/specifications.md#L108-L140) · [Approved M2 preparation and callback behavior](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md#L82-L96)

| Checked expectation | Observed evidence |
|---|---|
| Known directory aliases fail as file targets | All nine read/edit/write requests failed. Mutations had matching preapproval. Each handler received the original complete call payload and matching failed `call-1` result, followed by finish carrying the same failed `ExecutionResult` returned to the caller. `app/src/agent_playbook/execution/adapters/fake.py:146`; `app/tests/execution/test_fake_preparation.py:359`. |
| Directory evidence applies across all three rule collections and an extra grant cannot change the kind | Independent cases supplied directory evidence separately in availability, preapproval and denial, including declarations for a different tool. A matching read grant could not make `docs` a file in any case. A declared `docs/private/` also establishes its ancestor `docs` as a directory, using the same lexical fact as DD02's working-directory ancestry. This uses a single action target and a directory supplied by the invocation. DD03/F01 concerns competing file targets without that explicit directory evidence. `fake.py:124`, `:146` and `:214`; `test_fake_preparation.py:405`. |
| Availability, preapproval and denial retain their roles | With broad `docs/` availability and narrow `docs/drafts/` edit preapproval, a file under drafts succeeded and a public edit without preapproval failed. An edit under the explicit `docs/drafts/private/` denial failed even after an exact availability and preapproval were added for that file. A read and a preapproved write at the same file succeeded under their own rules. The known directory anchors themselves failed as file targets. `fake.py:158`; `test_fake_preparation.py:258`. |
| Component normalization and extensionless paths still work | `docs/LICENSE` and `docs/sub/../guide.md` succeeded for read and preapproved edit/write. `README` likewise succeeded for each tool when explicitly available with the needed approvals. `README`, `docs/../outside.md` and `docs-old/guide.md` failed under the `docs/` scope alone. `fake.py:106`, `:148`; `test_fake_preparation.py:446` and `:459`. |
| Directory evidence is local to overlapping and reused invocations | On one harness and fake, A declared `docs/` and paused in its original `docs` call. B independently completed the same action with a consistent virtual file grant `docs`. A then resumed and failed its file call as expected. A and B retained their own complete transcripts and finish identities. A later reuse of B's request also succeeded. `fake.py:124`; `app/tests/execution/test_fake_adapter.py:302`. |

### Prior findings

| ID | Severity | Candidate disposition and evidence |
|---|---|---|
| DD01 | Medium | Closed. Raw NUL scopes were rejected by the public resolver and in each invocation policy group. The invocation delivered only start. `fake.py:203`. |
| DD02 | Medium | Closed. The working directory and a known ancestor remained unusable as file targets. Each probe received an ordinary failed tool outcome and normal finish. `fake.py:151`. |
| DD03 | Advisory | F01 is unchanged. The correction classifies explicit directory spelling and uses its lexical ancestry. It leaves the broader inconsistent-fixture question with the design owner. `designs/stages/04-agent-execution/m2-fake-execution/follow-ups.md:3`. |
| DD04 | Medium | Closed. Raw NUL-bearing absolute and relative configured working directories both raised before startup. `fake.py:312`. |
| DD05 | Medium | Closed. The raw `docs/`, `docs/.` and `docs/sub/..` action targets still failed for each tool. `fake.py:42` and `:146`; `test_fake_preparation.py:333`. |

No new design-drift finding requires a change. The only runtime diff is fake-local directory evidence. Earlier reviews, F01, M1, the harness, mapper and guarded designs have no delta. The internal simulated behavior introduces no supported command, configuration, installation behavior or product workflow requiring public documentation. This review requests no round 06.
