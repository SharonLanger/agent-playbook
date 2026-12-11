# S04.M2 round 04 test-gap review

**Verdict: PASS**

- **Role** — Independent read-only test-gap reviewer, GPT-6.2 Sol High.
- **Frozen candidate** — `27b578cea66e4426882ec400b31891550e821e37` on `stage-04-m2-fake-execution`, targeting `main` from `dec79885519f3e362f309307113fb7b4b91bbc24`. Prior published head `2e1113b41b9637b3e8fd4b8de05030ca669bfbd2` and prior code/test candidate `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` have identical `app/` trees. [Candidate](https://github.com/SharonLanger/agent-playbook/commit/27b578cea66e4426882ec400b31891550e821e37)
- **Authority and scope** — The pinned M2 contract at `ba43312d2997c24e8002f6e162ad108da01a7a8a` and Sharon’s explicit round-four authorization recorded in [review status](../status.md#final-design-review-correction-authorization). This review covers the reopened M2-T04 directory-target issue and checks regressions on the same frozen candidate. No checkout or PR edits. `app/examples/` was excluded. [M2 test cases](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/test-cases.md)

## Finding and disposition

**DD05 · Medium · Directory-only spelling reached successful fake file operations. Closed.** A scripted `read_file`, `edit_file` or `write_file` under the recursive `docs/` scope must report a failed tool result when the original target is `docs/`, `docs/.` or `docs/sub/..`. A matching preapproval is present for each mutation tool. The stream retains the attempted call and its linked result, then finishes normally with the same failed execution result the caller receives. Valid intermediate parent components still normalize, and a path normalized outside the recursive scope fails.

The maintained matrix asserts each original tool name and path, a matching failed observation and diagnostic, and normal failed execution. `Recorder.pairs()` requires one typed call/result pair with matching execution-local IDs, while `run_fake()` asserts a single start, a single finish as the last event and finish/caller object identity. The prior runtime retained the same approvals and all nine cases failed specifically because the tool observation was `SUCCEEDED`. On the candidate all nine pass. The three file-scope control cases also pass on both runtimes. One additional in-memory control that rejected every parent component failed every allowed descendant, and another that ignored collected path scopes failed every outside-target check. [New T04 nodes](https://github.com/SharonLanger/agent-playbook/blob/27b578cea66e4426882ec400b31891550e821e37/app/tests/execution/test_fake_preparation.py#L284-L330) · [Shared pairing and finish assertions](https://github.com/SharonLanger/agent-playbook/blob/27b578cea66e4426882ec400b31891550e821e37/app/tests/execution/fake_support.py#L143-L182)

No new findings. Prior required findings TG01/TG02 and DD01/DD02/DD04 remain closed. DD03 remains the recorded design advisory in F01 about conflicting virtual file/directory roles.

## Acceptance mapping at this SHA

The [round-one acceptance map](../round-01/test-gap.md#m2-acceptance-map) contains each approved T01–T09 row, the four survey regressions and M1 follow-through. The [round-two update](../round-02/test-gap.md#acceptance-coverage-at-this-sha) records the strengthened cwd and overlap tests and DD01/DD02. The [round-three update](../round-03/test-gap.md#acceptance-coverage-at-this-sha) adds DD04. Those tests and support files are unchanged. All reran with the new virtual-path guard active. The current candidate adds exactly these twelve M2-T04 nodes in `app/tests/execution/test_fake_preparation.py`.

| Node and parameter IDs | Assertions |
|---|---|
| `test_t04_directory_spelling_cannot_be_used_as_a_file_target[trailing-separator-read_file]`, `[trailing-separator-edit_file]`, `[trailing-separator-write_file]` | One original `docs/` call per tool, one matching failed tool result, usable-file-path diagnostic carried into the normally returned failed execution and finish identity. |
| `test_t04_directory_spelling_cannot_be_used_as_a_file_target[terminal-dot-read_file]`, `[terminal-dot-edit_file]`, `[terminal-dot-write_file]` | Same observations with original `docs/.` spelling. |
| `test_t04_directory_spelling_cannot_be_used_as_a_file_target[terminal-parent-read_file]`, `[terminal-parent-edit_file]`, `[terminal-parent-write_file]` | Same observations with original `docs/sub/..` spelling. |
| `test_t04_intermediate_parent_component_preserves_file_scope[read_file]`, `[edit_file]`, `[write_file]` | Same recursive `docs/` grant and matching approvals for writes/edits. The two original paths arrive in order with separately paired IDs. `docs/sub/../guide.md` succeeds and `docs/../outside.md` fails. |

## Independent checks

Commands ran from `app/` unless specified. Pytest used `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`. Each fault control changed imported code only in its own process, leaving the checkout unchanged. Failed fault-control cases were expected and were checked for the intended assertion.

| Check | Observed result |
|---|---|
| `git rev-parse HEAD`, `git status --short`, `git diff --check 2e1113b41b9637b3e8fd4b8de05030ca669bfbd2 27b578cea66e4426882ec400b31891550e821e37`, and `git diff --check dec79885519f3e362f309307113fb7b4b91bbc24 27b578cea66e4426882ec400b31891550e821e37` from repository root | Exact candidate, clean checkout and no whitespace findings. |
| `git diff --quiet 4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231 2e1113b41b9637b3e8fd4b8de05030ca669bfbd2 -- app` from repository root | Exit 0, prior code/test candidate and prior published head share the same application tree. |
| `.venv/bin/python --version` | Python 3.13.5. |
| `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | **213 passed in 2.56s**, with no skips. Includes 96 inherited and 117 M2 tests. |
| `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution/test_harness.py tests/execution/test_fake_adapter.py tests/execution/test_fake_mapper.py tests/execution/test_fake_preparation.py` | **117 passed in 0.17s**. |
| `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pyright --project pyproject.toml src/agent_playbook/execution/adapters/fake.py tests/execution/test_fake_preparation.py tests/execution/test_harness.py` | Strict Pyright **0 errors, 0 warnings, 0 informations**. |
| `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/s04-r4-old-directory-spelling-control.py -q -p no:cacheprovider --tb=short tests/execution/test_fake_preparation.py -k 'directory_spelling_cannot_be_used_as_a_file_target or intermediate_parent_component_preserves_file_scope'` | Loaded `fake.py` from `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` with `git show`, evaluated it in memory, and ran the new test fixtures. **9 intentional failures** at the observed tool status and **3 controls passed**. |
| Same focused selector and options through `/tmp/s04-r4-overbroad-directory-control.py` | In-memory check treated any `..` component as a directory. **3 intentional failures** because each otherwise allowed descendant failed, with **9 rejection regressions passed**. |
| Same focused selector and options through `/tmp/s04-r4-overbroad-scope-control.py` | In-memory scope matcher accepted every path for the matching tool. **3 intentional failures** because each outside target succeeded, with **9 rejection regressions passed**. |

The tests establish simulated path handling and observed callback behavior. Native filesystem effects, path-kind enforcement and provider behavior remain Stage 05 evidence. The orchestrator owns the full application gate, Atlas, installed-wheel verification and hosted PR quality checks.
