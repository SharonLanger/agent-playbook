# S04.M2 round 03 implementation

**Author role:** Coder
**Candidate:** `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231`
**Prior code/test candidate:** `99b380d1c857a415d3e9312f498d81847c4bfc6d`
**Branch and implementation base:** `stage-04-m2-fake-execution` from `dec79885519f3e362f309307113fb7b4b91bbc24`
**Approved contract:** `ba43312d2997c24e8002f6e162ad108da01a7a8a`

## DD04 correction and test mapping

Round 02 rejected NUL-bearing scope declarations before normalization. Its working-directory path was still normalized by `abspath` directly. In the reviewed runtime, a malformed directory segment followed by `..` disappeared during normalization and allowed a default fake read under a different effective directory.

`app/src/agent_playbook/execution/adapters/fake.py` now checks the original explicit working-directory value before calling `abspath` or preparing any options. A NUL produces a `ValueError` with the fake adapter, original escaped value and invalid character. The M1 settings constructor is unchanged. Ordinary absolute, relative and omitted values keep the existing path behavior.

M2-T04 and M1-T13 gain `app/tests/execution/test_fake_preparation.py::test_t04_nul_working_directory_is_rejected_before_preparation[absolute]` and `[relative]`. The fixtures use `/repo/unusable\0directory/..` and `unusable\0directory/..` with default available tools, a valid explicit denial and a read scenario. They assert that the original setting survives M1 construction, the adapter is entered once after start, the original descriptive exception reaches the caller, and no resolution, session, mapper input, attempt, cleanup or finish occurs. The valid absolute, relative and invocation-start fallback controls from the earlier rounds still pass. All other acceptance mappings are retained from rounds 01 and 02.

## Verification and limitations

- From `app` with CPython 3.13.5 and the locked dependencies, `.venv/bin/python -m pytest -q tests/execution` passed **201 cases in 2.28 seconds**, including both new variants. Scoped `.venv/bin/python -m pyright src/agent_playbook/execution tests/execution` passed with zero errors and warnings. Scoped Ruff lint and format, repo-root `git diff --check`, and `python3 designs/atlas/build.py --check` passed.
- In a fresh Python process, a negative control loaded the actual `FakeAdapter.run` from `99b380d1c857a415d3e9312f498d81847c4bfc6d` in memory and used it with the current public harness and acceptance tests. Both malformed values produced a successful simulated read and finish through the prior method. Running the two new pytest nodes with that method exited 1 with two expected `DID NOT RAISE ValueError` failures. The control made no working-tree edits.
- The orchestrator owns the full quality gate, clean release, isolated wheel smoke, hosted status and independent review evidence for this candidate. The fake's path policy remains lexical and scoped to its simulated workspace. Stage 05 owns native filesystem and provider enforcement evidence.
