# S04.M2 round 04 implementation

**Author role:** Coder
**Candidate:** `27b578cea66e4426882ec400b31891550e821e37`
**Prior published head:** `2e1113b41b9637b3e8fd4b8de05030ca669bfbd2`
**Prior reviewed runtime:** `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231`
**Branch and implementation base:** `stage-04-m2-fake-execution` from `dec79885519f3e362f309307113fb7b4b91bbc24`
**Approved contract:** `ba43312d2997c24e8002f6e162ad108da01a7a8a`

## Final design-review correction

The prior fake normalized `docs/`, `docs/.` and `docs/sub/..` to the same path as the recursive `docs/` scope. The normalized path then passed the file permission check and reported success under the available read or preapproved edit or write. `git diff --exit-code 4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231 2e1113b41b9637b3e8fd4b8de05030ca669bfbd2 -- app` returned zero with no diff, confirming that the prior published head contained the reviewed runtime and tests.

`app/src/agent_playbook/execution/adapters/fake.py` now captures the terminal component of the original action target before normalization. A trailing separator, terminal `.` or terminal `..` supplies lexical directory evidence and uses the existing failed tool-result path. The existing check for the working directory and its known ancestors also still applies. Other normalized file targets use the existing availability, approval and denial rules. The simulated call retains the authored path in its input. The change introduces no filesystem lookup, inferred path type or shared M1 contract change. F01 stays with the design owner.

## Acceptance mapping delta

| Acceptance | Pytest node | Assertions |
|---|---|---|
| M2-T04, final design-review directory target | `app/tests/execution/test_fake_preparation.py::test_t04_directory_spelling_cannot_be_used_as_a_file_target` | Nine variants cross `read_file`, `edit_file` and `write_file` with literal `docs/`, `docs/.` and `docs/sub/..` targets. Each runs one action through public `Harness` and `FakeAdapter` at `/repo` with an available `docs/` scope and matching preapproval for edit/write. The test observes the original call name and input, its failed ID-linked tool result and normal execution failure with the same diagnostic. The recorder requires one start, one finish, and identity between the finish result and caller result. |
| M2-T04, lexical controls | `app/tests/execution/test_fake_preparation.py::test_t04_intermediate_parent_component_preserves_file_scope` | Each tool runs with the same working directory, recursive scope and preapproval rule. `docs/sub/../guide.md` succeeds and `docs/../outside.md` fails. The handler observes both original target strings and ID-linked results in order. |

The initial acceptance map and previous refinement coverage are retained in the round 01 through 03 reports.

## Verification

- **Red before runtime change.** With only the new tests added to the previously published head, run from `app` using locked CPython 3.13.5, `.venv/bin/python -m pytest -q --tb=short tests/execution/test_fake_preparation.py -k 'directory_spelling or intermediate_parent_component'` exited 1 with **9 failed, 3 passed, 45 deselected in 0.21 seconds**. Every directory-target case failed the required status assertion because the old mapper path delivered `ToolStatus.SUCCEEDED`. All three in-scope and out-of-scope file controls passed.
- **Green after runtime change.** The same command exited zero with **12 passed, 45 deselected in 0.04 seconds**.
- From `app`, `.venv/bin/python -m pytest -q tests/execution` passed **213 tests in 2.39 seconds**. `.venv/bin/python -m pyright src/agent_playbook/execution tests/execution` reported **zero errors and warnings**. `.venv/bin/ruff check src/agent_playbook/execution tests/execution` and `.venv/bin/ruff format --check src/agent_playbook/execution tests/execution` passed. Ruff reported 26 files already formatted.
- From the repository root, `git diff --check` and `python3 designs/atlas/build.py --check` passed.
- The orchestrator owns the full gate, clean release, isolated installed-wheel smoke, hosted status and independent review evidence for the frozen candidate. Stage 05 retains native filesystem and provider enforcement evidence.
