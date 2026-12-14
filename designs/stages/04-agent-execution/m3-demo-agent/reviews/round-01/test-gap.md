# S04.M3 round 01 independent test-gap review

**Verdict — PASS.** Every required automated subcase has concrete, passing evidence. No required test-gap findings. This verdict covers the frozen source and test candidate `0795977556d1d1c734878c14224169c21e077980` against implementation base `4a199732bca8760d04185aa80866bccf620c8f69`.

**Author role** — Independent test-gap reviewer. The orchestrator retains the actual model assignment, gate output, manual demonstration, Atlas and installed-wheel verification in the round record.

The review used the [pinned handoff][handoff], [approved M3 package at `d6c37c9`][contract] and base repository instructions. The governing decisions are Q33, Q34 and Q36 and the inherited callback, terminal delivery and cleanup rules. The deterministic fixtures run through the maintained `agents/demo` entry point or the public role with the existing harness and fake mapper. Tests sit under `app/tests/agents/` and `app/tests/execution/`. The relevant agent execution and harness explorations preserve earlier alternatives. Acceptance comes from the pinned milestone and inherited M1/M2 contracts.

## Independent execution

From `/workspace/agent-playbook/app` with the existing project virtual environment:

```bash
export PATH=/workspace/scratch/s04-m3-tools/bin:$PATH
export UV_CACHE_DIR=/tmp/s04-m3-uv-cache
git rev-parse HEAD
git status --porcelain=v1
./.venv/bin/python --version
uv --version
./.venv/bin/python -B -m pytest -p no:cacheprovider -vv tests/agents/test_demo_agent.py tests/agents/test_demo_cli.py tests/execution/test_fake_adapter.py -k m3
./.venv/bin/python -B -m pytest -p no:cacheprovider -q tests/agents/test_demo_agent.py tests/agents/test_demo_cli.py tests/execution
git rev-parse HEAD
git status --porcelain=v1
```

| Command | Observed result at `0795977556d1d1c734878c14224169c21e077980` |
| --- | --- |
| SHA and status checks bracketing the runs | Candidate SHA above and empty porcelain status before and after. Exit 0. |
| Interpreter and uv | Python `3.13.5`, uv `0.13.6 (x86_64-unknown-linux-gnu)`. Pytest `8.4.2` on Linux. Exit 0. |
| Exact M3 nodes with `-k m3` | `28 passed, 39 deselected in 0.11s`. Exit 0. The full run below includes the deselected regressions. |
| Demo role, demo CLI and complete `tests/execution` | `259 passed in 3.11s`. Exit 0. No skips or expected failures reported. |
| `git diff --check 4a199732bca8760d04185aa80866bccf620c8f69 0795977556d1d1c734878c14224169c21e077980` | Exit 0 with empty output. |

## Approved M3 coverage

Paths and exact pytest nodes are relative to `app/`. Every **PASS** below is from the independent targeted run at `0795977556d1d1c734878c14224169c21e077980`, with the same nodes included in the 259-test run. Line references point to the reviewed candidate. The [approved acceptance cases][cases] define the subcases.

### M3-T01 · The same role runs visibly or quietly

| Approved assertion | Exact pytest node | Meaningful assertion | Result |
| --- | --- | --- | --- |
| Supplied stream displays start | `tests/agents/test_demo_agent.py::test_m3_t01_live_demo_returns_the_finish_result` | First flushed line is `DemoAgent started` and first observed event is `execution_started`. [Role assertions][role-live] | PASS |
| Supplied stream displays mapped text | `tests/agents/test_demo_agent.py::test_m3_t01_live_demo_returns_the_finish_result` | Second flushed line is `Starting the scripted actions.` and the second shared event is `text_produced`. The test wraps and awaits the production handler and runs the production fake and mapper. [Role assertions][role-live] | PASS |
| First read call/result pair precedes the second pair | `tests/agents/test_demo_agent.py::test_m3_t01_live_demo_returns_the_finish_result` | Exact output and flush sequence places `call-1  read_file docs/intro.md`, `call-1  succeeded` immediately after text. The callback list also requires a call followed by a result. [Role assertions][role-live] | PASS |
| Second read call/result pair follows the first | `tests/agents/test_demo_agent.py::test_m3_t01_live_demo_returns_the_finish_result` | Exact output and flush sequence then requires `call-2  read_file docs/setup.md`, `call-2  succeeded` with the matching two callback types. [Role assertions][role-live] | PASS |
| Finish follows both reads | `tests/agents/test_demo_agent.py::test_m3_t01_live_demo_returns_the_finish_result` | Exact output and flush sequence ends at `Finished  completed`. The final and only terminal event in the exact event sequence is `ExecutionFinished`. [Role assertions][role-live] | PASS |
| Default constructor completes with the same request and scenario | `tests/agents/test_demo_agent.py::test_m3_t01_default_constructor_is_quiet` | Runs `DemoAgent(Harness(FakeAdapter(actions=_ACTIONS)))` with the same task and asserts equality to the default completed result. [Quiet assertions][role-quiet] | PASS |
| Default constructor leaves both stdout and stderr empty | `tests/agents/test_demo_agent.py::test_m3_t01_default_constructor_is_quiet` | `capsys.readouterr() == ("", "")` after the run. [Quiet assertions][role-quiet] | PASS |
| Await returns the identical completed result carried by finish | `tests/agents/test_demo_agent.py::test_m3_t01_live_demo_returns_the_finish_result` | Asserts both `result == ExecutionResult(ExecutionStatus.COMPLETED)` and `result is finish.result`. [Role assertions][role-live] | PASS |

### M3-T02 · Controlled disconnect

| Approved assertion | Exact pytest node | Meaningful assertion | Result |
| --- | --- | --- | --- |
| First result is visible with the injected disconnecting fake | `tests/agents/test_demo_agent.py::test_m3_t02_disconnect_leaves_only_the_first_read_visible` | The two-read fake uses `disconnect_after=1`. Exact stream prefix ends at `call-1  succeeded` after its call. [Role disconnect][role-disconnect] | PASS |
| Await raises `ConnectionError` | `tests/agents/test_demo_agent.py::test_m3_t02_disconnect_leaves_only_the_first_read_visible` | `pytest.raises(ConnectionError, match=...)` checks the exception and disconnect count surfaced by `agent.run`. [Role disconnect][role-disconnect] | PASS |
| Second call and finish are absent in the role's output | `tests/agents/test_demo_agent.py::test_m3_t02_disconnect_leaves_only_the_first_read_visible` | Full stream equality to `_FIRST_READ` excludes any second call, second result or finish line. [Role disconnect][role-disconnect] | PASS |
| CLI shows the first result and stops before a second read or finish | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[disconnect]` | Exact stdout includes start, mapped text, first call and first success only. The flush timeline adds the error after the first success and contains zero waits. [CLI assertions][cli] | PASS |
| CLI reports the failure | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[disconnect]` | Exact stderr is `DemoAgent failed: Fake session disconnected after 1 actions\n`. [CLI assertions][cli] | PASS |
| CLI exits 1 | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[disconnect]` | Executing package `__main__` with `runpy` raises `SystemExit` and `.code == 1`. [CLI assertions][cli] | PASS |

### M3-T03 · Per-invocation permissions change the outcome

| Approved assertion | Exact pytest node | Meaningful assertion | Result |
| --- | --- | --- | --- |
| Same role and two-read fake with default outcome complete the ordinary request | `tests/agents/test_demo_agent.py::test_m3_t03_same_role_uses_each_invocations_permissions` | One role, harness and adapter are constructed. The first `agent.run` returns the default completed result, with both successful pairs and completed finish in the first output segment. [Permissions test][role-permissions] | PASS |
| Changed per-call settings reach the adapter through the public call | `tests/agents/test_demo_agent.py::test_m3_t03_same_role_uses_each_invocations_permissions` | The second request differs by a `ToolRequest("read_file", ("docs/setup.md",))` denial. Using the same role and fake, the output still contains first read success and the same second read call, then the second result changes to failure. This checks the effect of the policy in the production fake. [Permissions test][role-permissions] | PASS |
| Failed second tool result is followed by normal finish | `tests/agents/test_demo_agent.py::test_m3_t03_same_role_uses_each_invocations_permissions` | The second output segment has `call-2  failed` immediately followed by `Finished  failed`. [Permissions test][role-permissions] | PASS |
| Returned outcome is `FAILED` with the adapter's denial reason | `tests/agents/test_demo_agent.py::test_m3_t03_same_role_uses_each_invocations_permissions` | Asserts equality to `ExecutionResult(ExecutionStatus.FAILED, error="read_file is explicitly denied at 'docs/setup.md'")`. [Permissions test][role-permissions] | PASS |

### M3-T04 · Substitute only the adapter

| Approved assertion | Exact pytest node | Meaningful assertion | Result |
| --- | --- | --- | --- |
| Same role class, harness, request task and `run(request)` API work with a different adapter | `tests/agents/test_demo_agent.py::test_m3_t04_substituted_adapter_keeps_request_and_result_identity` | The test-local `SearchAdapter` replaces the fake in the ordinary `DemoAgent(Harness(...), output=...).run(request)` path. Output still starts and finishes normally. [Substitution test][role-substitution] | PASS |
| Adapter receives supplied request object | `tests/agents/test_demo_agent.py::test_m3_t04_substituted_adapter_keeps_request_and_result_identity` | `len(seen) == 1 and seen[0] is request`. [Substitution test][role-substitution] | PASS |
| Stream displays distinct adapter text | `tests/agents/test_demo_agent.py::test_m3_t04_substituted_adapter_keeps_request_and_result_identity` | Exact output includes `Checking the note index.` from the substitute's `TextProduced`. [Substitution test][role-substitution] | PASS |
| Stream displays a non-file tool call with no fabricated ID or path | `tests/agents/test_demo_agent.py::test_m3_t04_substituted_adapter_keeps_request_and_result_identity` | The substitute emits `ToolCallObserved(None, "lookup", {"query": "setup"})` and a result with no ID. Exact call/result lines are `lookup` and `succeeded`. [Substitution test][role-substitution] | PASS |
| Caller receives both the adapter's result object and its known final text | `tests/agents/test_demo_agent.py::test_m3_t04_substituted_adapter_keeps_request_and_result_identity` | Asserts `result is expected` and `result.final_text == "Two notes found"`. [Substitution test][role-substitution] | PASS |

### M3-T05 · Pacing at the module entry point

| Approved assertion | Exact pytest node | Meaningful assertion | Result |
| --- | --- | --- | --- |
| No flag requests zero sleeps through the CLI | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[omitted]` | Recorded wait list is exactly `[]`. The separate flush timeline is `_COMPLETED` with zero interleaved waits. [CLI assertions][cli] | PASS |
| No flag retains completed events and exits 0 | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[omitted]` | Full stdout is ordered `_COMPLETED`, including both reads and `Finished  completed`. Stderr is empty and `SystemExit.code == 0`. [CLI assertions][cli] | PASS |
| Explicit `--delay 0` requests zero sleeps through the CLI | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[zero]` | Wait list is exactly `[]`. Flush timeline is `_COMPLETED` with zero interleaved waits. [CLI assertions][cli] | PASS |
| Explicit `--delay 0` retains completed events and exits 0 | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[zero]` | Full stdout uses the same ordered `_COMPLETED` list, stderr is empty and `SystemExit.code == 0`. [CLI assertions][cli] | PASS |
| `--delay 15` requests two fifteen-second waits | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[paced-success]` | Exact recorded waits are `[15, 15]`. [CLI assertions][cli] | PASS |
| First positive wait occurs after first call and before first result | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[paced-success]` | Exact timeline begins with flushed start, mapped text, call 1, `15`, result 1. [CLI assertions][cli] | PASS |
| Second positive wait occurs after second call and before second result and finish | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[paced-success]` | Timeline continues call 2, `15`, result 2, `Finished  completed`. Exact sequence excludes extra waits. [CLI assertions][cli] | PASS |
| `--delay 15` retains completed events and exits 0 | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[paced-success]` | Exact stdout is that same `_COMPLETED` list, stderr is empty and `SystemExit.code == 0`. All three success cases share the non-derived expected line sequence. [CLI assertions][cli] | PASS |
| `--disconnect --delay 15` requests one wait at the same boundary | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[paced-disconnect]` | Wait list is exactly `[15]`. The timeline is flushed start, mapped text, call 1, `15`, result 1, then the controlled failure. [CLI assertions][cli] | PASS |
| Paced disconnect retains the unpaced failure outcome and exits 1 | `tests/agents/test_demo_cli.py::test_m3_t02_t05_module_output_and_waits[paced-disconnect]` | Uses the same stdout prefix and stderr error as `[disconnect]`. Exact stdout ends at first success, and `SystemExit.code == 1`. [CLI assertions][cli] | PASS |
| Adapter's omitted constructor delay invokes no awaited sleep | `tests/execution/test_fake_adapter.py::test_m3_t05_fake_skips_sleep_with_zero_delay[default]` | Omits `delay_seconds`. A sleep substitute fails if awaited and the result must complete with exactly one successful pair and an identical terminal result. [Fake zero-wait test][fake-zero] [Recorder helpers][fake-helpers] | PASS |
| Adapter's explicit `delay_seconds=0.0` invokes no awaited sleep | `tests/execution/test_fake_adapter.py::test_m3_t05_fake_skips_sleep_with_zero_delay[zero]` | Supplies zero to the same fixture and requires the same no-wait and completed outcome. [Fake zero-wait test][fake-zero] [Recorder helpers][fake-helpers] | PASS |

### M3-T06 · Delay validation and pending-wait cancellation

| Approved assertion | Exact pytest node | Meaningful assertion | Result |
| --- | --- | --- | --- |
| Positive fractional delay reaches sleep unchanged for a successful action | `tests/execution/test_fake_adapter.py::test_m3_t06_fractional_delay_is_awaited_before_the_action_result[allowed]` | Exact typed timeline places `0.25` between call and matching successful result. Requires normal finish and returned `COMPLETED`. [Fractional checks][fake-fraction] | PASS |
| Positive delay also waits for a blocked action | `tests/execution/test_fake_adapter.py::test_m3_t06_fractional_delay_is_awaited_before_the_action_result[blocked]` | Exact typed timeline places `0.25` between the call and the failed result with the denial reason. Requires normal finish and a returned `FAILED` result with that reason. [Fractional checks][fake-fraction] | PASS |
| Negative fake delay rejected before execution | `tests/execution/test_fake_adapter.py::test_m3_t06_invalid_delay_is_rejected_during_construction[negative]` | Constructor rejects `-0.5` with `ValueError` mentioning `delay_seconds`. [Constructor validation][fake-invalid] | PASS |
| NaN fake delay rejected before execution | `tests/execution/test_fake_adapter.py::test_m3_t06_invalid_delay_is_rejected_during_construction[nan]` | Constructor rejects `float("nan")` with `ValueError` mentioning `delay_seconds`. [Constructor validation][fake-invalid] | PASS |
| Positive infinite fake delay rejected before execution | `tests/execution/test_fake_adapter.py::test_m3_t06_invalid_delay_is_rejected_during_construction[positive-infinity]` | Constructor rejects `float("inf")` with `ValueError` mentioning `delay_seconds`. [Constructor validation][fake-invalid] | PASS |
| Negative infinite fake delay rejected before execution | `tests/execution/test_fake_adapter.py::test_m3_t06_invalid_delay_is_rejected_during_construction[negative-infinity]` | Constructor rejects `float("-inf")` with `ValueError` mentioning `delay_seconds`. [Constructor validation][fake-invalid] | PASS |
| Out-of-range integer rejected before execution | `tests/execution/test_fake_adapter.py::test_m3_t06_invalid_delay_is_rejected_during_construction[out-of-float-range]` | Additional implementation edge case. Constructor rejects `10**400` with `ValueError` mentioning `delay_seconds`. [Constructor validation][fake-invalid] | PASS |
| Wrong constructor type, boolean, rejected before execution | `tests/execution/test_fake_adapter.py::test_m3_t06_invalid_delay_is_rejected_during_construction[boolean]` | Constructor rejects `True` with `TypeError` mentioning `delay_seconds`. [Constructor validation][fake-invalid] | PASS |
| Wrong constructor type, numeric-looking string, rejected before execution | `tests/execution/test_fake_adapter.py::test_m3_t06_invalid_delay_is_rejected_during_construction[nonnumeric]` | Constructor rejects the string `"0.25"` with `TypeError` instead of coercing it. [Constructor validation][fake-invalid] | PASS |
| Negative CLI delay produces a usage error before start and exits 2 | `tests/agents/test_demo_cli.py::test_m3_t06_invalid_cli_delay_exits_before_execution[negative]` | `--delay -1` yields empty stdout, stderr containing `usage:`, `error:` and `--delay`, and `SystemExit.code == 2`. [CLI validation][cli-invalid] | PASS |
| NaN CLI delay produces a usage error before start and exits 2 | `tests/agents/test_demo_cli.py::test_m3_t06_invalid_cli_delay_exits_before_execution[nan]` | `--delay nan` yields empty stdout, the usage/option diagnostic and code 2. [CLI validation][cli-invalid] | PASS |
| Positive infinite CLI delay produces a usage error before start and exits 2 | `tests/agents/test_demo_cli.py::test_m3_t06_invalid_cli_delay_exits_before_execution[positive-infinity]` | `--delay inf` yields empty stdout, the usage/option diagnostic and code 2. [CLI validation][cli-invalid] | PASS |
| Negative infinite CLI delay produces a usage error before start and exits 2 | `tests/agents/test_demo_cli.py::test_m3_t06_invalid_cli_delay_exits_before_execution[negative-infinity]` | `--delay=-inf` supplies the negative infinity as the flag value, and yields empty stdout, the usage/option diagnostic and code 2. [CLI validation][cli-invalid] | PASS |
| Nonnumeric CLI delay produces a usage error before start and exits 2 | `tests/agents/test_demo_cli.py::test_m3_t06_invalid_cli_delay_exits_before_execution[nonnumeric]` | `--delay soon` yields empty stdout, the usage/option diagnostic and code 2. [CLI validation][cli-invalid] | PASS |
| Missing CLI delay value produces a usage error before start and exits 2 | `tests/agents/test_demo_cli.py::test_m3_t06_invalid_cli_delay_exits_before_execution[missing-value]` | Bare `--delay` yields empty stdout, the usage/option diagnostic and code 2. [CLI validation][cli-invalid] | PASS |
| Cancel at a synchronized pending wait | `tests/execution/test_fake_adapter.py::test_m3_t06_cancel_during_sleep_propagates_and_closes_session` | The sleep substitute asserts `0.25`, signals `waiting` and holds on `release`. After the synchronization, the test asserts the run is pending and the session is open before calling `run.cancel(...)`. [Cancellation test][fake-cancel] | PASS |
| Tool call is visible when cancellation is requested | `tests/execution/test_fake_adapter.py::test_m3_t06_cancel_during_sleep_propagates_and_closes_session` | Exact recorder prefix includes start, text and `ToolCallObserved("call-1", "read_file", {"path": "docs/example.md"})` before cancellation. [Cancellation test][fake-cancel] | PASS |
| Cancellation escapes without converting to a returned result | `tests/execution/test_fake_adapter.py::test_m3_t06_cancel_during_sleep_propagates_and_closes_session` | Await raises `CancelledError` with the cancellation message. Asserts `run.cancelled()`, the recorded failure is that same exception and the adapter recorded no return. [Cancellation test][fake-cancel] | PASS |
| Existing cleanup closes the one started session | `tests/execution/test_fake_adapter.py::test_m3_t06_cancel_during_sleep_propagates_and_closes_session` | Requires one session and zero releases before cancellation, then release list equals the original single session list. `FakeProbe` records the call and invokes the real close method. [Cancellation test][fake-cancel] [Probe implementation][fake-probe] | PASS |
| Tool result and normal finish remain absent | `tests/execution/test_fake_adapter.py::test_m3_t06_cancel_during_sleep_propagates_and_closes_session` | After awaiting cancellation and leaving the task group, the exact shared event list is still the start/text/call prefix. [Cancellation test][fake-cancel] | PASS |

## False-pass review and limitations

- CLI timing tests run the actual package `__main__` path with `runpy.run_module`, `sys.argv`, separate stdout and stderr streams and a temporary working directory. They compare fixed output and record independently the sleeps and each flushed line. A wait added before a call, after a result, after disconnect or outside the prescribed pair would change those lists. This verifies Python `SystemExit` values under in-process execution. Real elapsed time, OS process output and installed package isolation are covered by the orchestrator's separate verification.
- The role tests use the production harness, fake and mapper. T01's recording wrapper calls the actual renderer, and the exact shared-event and line lists plus `is` comparison distinguish ordered delivery, displayed content and result identity. T02 tests observable output absence; base M2 execution tests in the 259-test run also check actual callback suppression and cleanup after adapter exceptions. T03 uses the fake's default outcome with a denial scoped to only the second path, so the first successful run and first successful tool result in the denied run establish the intended distinction. T04's result and request checks use object identity.
- The pending-wait test uses an event-controlled await, with no real delay or elapsed-time threshold. The first-completion race makes an implementation that returns before reaching the wait fail its pending-run assertion. Independent observation uses M2's existing test-only probe and the production cleanup path.
- **M3-TG-01 · Advisory · No required change.** The zero-delay stubs observe awaited sleeps, which is the agreed T05 wait invariant. A discarded coroutine from an accidental unawaited call can leave both wait lists empty and produce a runtime warning. The source guard visibly skips calling the sleeper for zero, and the candidate run reported no warning. A test that records function invocation, or strict warning handling, would distinguish the discarded-coroutine case if call-level coverage is later needed. [CLI recorder][cli] [Fake zero-wait test][fake-zero] [Fake guard][fake-guard]
- The review ran on Linux with the pinned interpreter and uv. The normal full application quality gate, Atlas, hosted status, installed wheel and three manual root commands are outside this independent review and are tracked by orchestration. The initial filename inventory was broader than intended and listed some personal-example paths. No example file contents were opened or used in the verification. The checkout was unchanged by this review.

[handoff]: https://github.com/SharonLanger/agent-playbook/blob/4ae52b41c66fd2bd89a345347b08fcc28b959534/designs/stages/04-agent-execution/m3-demo-agent/codex-handoff.md
[contract]: https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent
[cases]: https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent/test-cases.md
[role-live]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/agents/test_demo_agent.py#L36-L82
[role-quiet]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/agents/test_demo_agent.py#L85-L92
[role-disconnect]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/agents/test_demo_agent.py#L95-L106
[role-permissions]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/agents/test_demo_agent.py#L109-L138
[role-substitution]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/agents/test_demo_agent.py#L141-L175
[cli]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/agents/test_demo_cli.py#L12-L91
[cli-invalid]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/agents/test_demo_cli.py#L94-L116
[fake-zero]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/execution/test_fake_adapter.py#L43-L62
[fake-fraction]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/execution/test_fake_adapter.py#L65-L100
[fake-invalid]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/execution/test_fake_adapter.py#L103-L121
[fake-cancel]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/execution/test_fake_adapter.py#L124-L168
[fake-helpers]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/execution/fake_support.py#L148-L184
[fake-probe]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/execution/fake_support.py#L64-L117
[fake-guard]: https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/src/agent_playbook/execution/adapters/fake.py#L294-L300
