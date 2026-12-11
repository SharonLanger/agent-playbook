# S04.M2 round 03 test-gap review

**Verdict: PASS**

- **Role** — Independent read-only test-gap reviewer, GPT-6.2 Sol High.
- **Frozen candidate** — `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` on `stage-04-m2-fake-execution` targeting `main` from `dec79885519f3e362f309307113fb7b4b91bbc24`. Round-two candidate `99b380d1c857a415d3e9312f498d81847c4bfc6d`. [Candidate](https://github.com/SharonLanger/agent-playbook/commit/4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231)
- **Authority and scope** — Approved M2 contract `ba43312d2997c24e8002f6e162ad108da01a7a8a`, M1 follow-through `915e522853f1d61bc15c445398f77f3a06ed4409` and handover/survey `546ffa5c56b684d14022ecf20bc317892e102f43`. Compared the test and runtime changes with round two, verified DD04 and the prior required findings, and reran the full execution scope against the frozen code. No checkout or GitHub edits. `app/examples/` was excluded. [M2 cases](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/test-cases.md) · [M1 follow-through](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/test-cases.md)

## Findings and dispositions

| ID | Expected and observed | Disposition |
|---|---|---|
| **DD04 · Medium** | Reject an unusable raw working directory before lexical normalization removes its invalid component or any preparation consumes it. `test_fake_preparation.py::test_t04_nul_working_directory_is_rejected_before_preparation[absolute]` and `[relative]` both supply a NUL component immediately before `..`, with default availability and an explicit denial so an inadvertently started preparation is observable. They verify the original system setting, `ValueError` identifying the fake and supplied directory, the same failure at the caller, the original request at the sole adapter entry, exact start-only delivery, and zero resolutions, sessions, releases, messages, attempts and returns. Both fail with `DID NOT RAISE` when the round-two adapter is loaded in memory. Both also fail the zero-resolution assertion when rejection is moved after preparation but before startup, proving the new assertion checks the earlier boundary. Existing omitted, absolute and relative cwd cases provide valid controls. [Test](https://github.com/SharonLanger/agent-playbook/blob/4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231/app/tests/execution/test_fake_preparation.py#L521-L546) · [Implementation](https://github.com/SharonLanger/agent-playbook/blob/4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231/app/src/agent_playbook/execution/adapters/fake.py#L279-L287) | **Closed in test-gap review.** |
| **S04-M2-TG01 · Medium** | Both overlap fixtures still inspect the entire availability lists and empty approval/denial at the two startup boundaries. Appending the preceding invocation’s available scopes still fails both nodes. | **Remains closed.** |
| **S04-M2-TG02 · Medium** | The cwd fixtures still change cwd during first resolution. Deliberately recomputing the base afterward fails all three omitted-directory cases and the relative-directory case. The three absolute-directory controls pass. | **Remains closed.** |
| **DD01 and DD02 · Medium each** | The two malformed-scope and three directory-target regressions are unchanged and pass. All five still fail against round-one `fake.py` loaded in memory. | **Remain closed.** |
| **DD03 · Advisory** | The contract leaves conflicting virtual directory/file roles unspecified. F01 preserves that question for the design owner, with native enforcement left to Stage 05. | **Recorded, no test correction required.** |

No new findings.

## Acceptance coverage at this SHA

The [round-one matrix](../round-01/test-gap.md#m2-acceptance-map) lists every approved T01–T09 row/subcase, all four survey regressions and M1 follow-through. The [round-two update](../round-02/test-gap.md#acceptance-coverage-at-this-sha) records each refined or added T04/T05 node. The round-three test diff adds only the DD04 absolute/relative parameterized regression in `test_fake_preparation.py`. No existing execution assertion changed. The production diff adds a raw working-directory check before `abspath` and preparation, leaving valid cwd behavior and the existing session and stream paths covered by the same tests.

| IDs | Current evidence |
|---|---|
| **T01–T03** | Unchanged node map for normal result identity, mapping, start/finish callback sequencing, exception and disconnect suppression, cleanup precedence and cancellation. All nodes reran and passed. |
| **T04** | Round-one map and round-two corrections reran and passed, including original M1 resolver/permission/model/write follow-through, T04 lexical access traps and stronger cwd-entry isolation. DD04 supplements the working-directory and pre-start evidence, with the two concrete nodes above. |
| **T05** | Unchanged overlap, reuse and disconnect isolation nodes from round two. Both TG01 assertions remain effective under the repeated fault injection. |
| **T06–T09** | Unchanged nodes for setup/count/defaults, deterministic tool selection/order, missing ID and unknown outcome, per-action payload overrides, snapshots, deep acyclic evidence and cycles. All nodes reran and passed. |
| **SV01–SV04** | All survey nodes reran and passed. The alternate typed adapter is included in the strict Pyright run. The ordered action and permission changes do not alter any of the survey fixtures. |
| **M1** | The 96 inherited execution tests and M1 shared runtime declarations remain unchanged against the implementation base. The execution run includes these 96 and all 105 M2 nodes with no skips. |

## Independent checks

Commands ran from `app/` unless specified. Pytest used `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` to keep the checkout read-only. Fault controls modified imported code only in their own test process. The reported negative-control failures were intentional.

| Check | Result |
|---|---|
| `git rev-parse HEAD`, `git status --short`, `git diff --check 99b380d1c857a415d3e9312f498d81847c4bfc6d 4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` and `git diff --check dec79885519f3e362f309307113fb7b4b91bbc24 4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` from the repository root | Exact candidate, clean checkout and no whitespace findings. |
| `.venv/bin/python --version` | CPython 3.13.5. |
| `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | **201 passed in 2.40s**, no failures or skips. |
| `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution/test_harness.py tests/execution/test_fake_adapter.py tests/execution/test_fake_mapper.py tests/execution/test_fake_preparation.py` | **105 passed in 0.22s**. |
| `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pyright --project pyproject.toml src/agent_playbook/execution/adapters/fake.py tests/execution/fake_support.py tests/execution/test_fake_preparation.py tests/execution/test_fake_adapter.py tests/execution/test_harness.py` | Strict Pyright **0 errors, 0 warnings, 0 informations**. |
| DD04 round-two-runtime control using `/tmp/s04-r3-old-working-dir-control.py` with `-k 'nul_working_directory_is_rejected'` on `test_fake_preparation.py` | **2 intentional failures**, `DID NOT RAISE ValueError` in the absolute and relative cases. |
| DD04 after-preparation control using `/tmp/s04-r3-late-working-dir-control.py` with `-k 'nul_working_directory_is_rejected'` on `test_fake_preparation.py` | **2 intentional failures**, the denial reached resolution when the same `ValueError` was delayed until after preparation. |
| TG01 repeated fault using `/tmp/s04-r1-leaked-binding.py` with `-k 'overlap_during_delivery_then_reuse or overlap_after_preparation_and_before_startup'` on `test_fake_adapter.py` | **2 intentional failures**, both exact availability-list comparisons. |
| TG02 repeated fault using `/tmp/s04-r1-late-directory.py` with `-k 'root_defaults_for_each_file_tool_and_permission_group or public_resolver_and_relative_working_directory_preserve_group_meaning'` on `test_fake_preparation.py` | **4 intentional failures** and **3 passed** absolute-directory controls. |
| DD01/DD02 round-one-runtime control using `/tmp/s04-r2-old-fake-control.py` with `-k 'nul_scope_is_rejected or known_directories_cannot'` on `test_fake_preparation.py` | **5 intentional failures**, both missing scope exceptions and all three improperly successful directory reads. |

The tests exercise simulated paths and local event behavior. Concurrent scenarios retain explicit events, joined task groups and a cooperative test watchdog. Native filesystem and provider enforcement, live SDK behavior, and native cancellation remain Stage 05 evidence. The orchestrator owns the full application gate, Atlas, clean installed-wheel and hosted PR checks.
