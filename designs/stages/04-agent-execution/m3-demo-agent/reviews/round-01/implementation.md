# S04.M3 Round 01 implementation

- Author role — delegated coder, `gpt-6.2-sol`, high reasoning effort.
- Frozen candidate — `0795977556d1d1c734878c14224169c21e077980`, committed by the orchestrator after coder preflight.
- Implementation base — `4a199732bca8760d04185aa80866bccf620c8f69` on refreshed `origin/main`.
- Governing contract — `d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698`, approved by Sharon on December 14, 2026. [Approved milestone package](https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent)

## Implementation and placement

| Changed path | Responsibility |
|---|---|
| `app/src/agent_playbook/agents/demo/__init__.py` | Exposes the concrete role as `agent_playbook.agents.demo.DemoAgent`. |
| `app/src/agent_playbook/agents/demo/agent.py` | Implements Q33 and Q34 in the existing application-agent component. The `Agent` subclass forwards the exact request and its bound event handler to the injected harness and returns its result. The optional stream gets one flushed line for each shared event. Tool lines use the supplied name, status, ID and string path when available. An omitted stream makes the role quiet. |
| `app/src/agent_playbook/agents/demo/__main__.py` | Owns local argparse validation, construction of the two virtual reads and fake, and routing to stdout and stderr. Runs the same public role method. Completed runs exit 0. A disconnect reports the existing exception and exits 1. Invalid delay input produces an argparse usage error and exits 2. |
| `app/src/agent_playbook/execution/adapters/fake.py` | Implements Q36. The zero-default constructor option accepts nonnegative numeric seconds representable by the timer. It rejects booleans and nonnumeric types with `TypeError` and out-of-range values, including NaN and infinities, with `ValueError`. The adapter awaits one positive sleep after delivering each call and before its result, inside its existing session cleanup boundary. |
| `app/tests/agents/test_demo_agent.py` | Exercises the public role with the production harness and mapped fake, plus a compatible test-local adapter. |
| `app/tests/agents/test_demo_cli.py` | Uses `runpy` to exercise the actual module entry point, with recorded flushes, separate waits, both output streams and the exit status. |
| `app/tests/execution/test_fake_adapter.py` | Adds direct adapter regressions for default and explicit zero, fractional success and denial, constructor validation, and cancellation with session cleanup. |
| `app/docs/cli.md` | Documents the full-speed, 30-second and disconnect commands, expected outputs and exit behavior. |

The approved role, adapter and callback decisions preserve the project’s provider isolation. The role consumes shared events and the existing harness owns lifecycle and result delivery. The CLI supplies the fake scenario with virtual data. The fake owns the wait and its session cleanup. Tests use maintained application paths and pinned tools. The design and Atlas describe approved design and default-branch status, while this round records code and evidence on a pending implementation branch.

## Implemented assertions

| ID | Coverage |
|---|---|
| M3-T01 | Exact start, mapped text, ordered call/result pairs for both paths, and finish. Every displayed line flushes. The completed return is the same result object carried by finish. The default constructor completes with empty stdout and stderr. |
| M3-T02 | The role raises the first-action disconnect after rendering the first successful result. The exact output excludes the second call and finish. The module reports the failure on stderr after the first result and exits 1. |
| M3-T03 | The same role, harness and fake complete an ordinary request, then apply a changed permission policy on the next request. The second read is denied, the role renders a failed tool result and normal failed finish, and the returned status and denial reason are exact. |
| M3-T04 | The same role accepts a substituted compatible adapter through the same harness construction and invocation. The adapter receives the request by identity. The stream renders distinct text and the ID-less, pathless non-file call, plus the ID-less result. The returned object is the adapter’s result, including its final text. |
| M3-T05 | Both omitted and explicit zero cause no waits at either the module or the fake. Full-speed and paced CLI output and success status match. A delay of 15 places one wait between each flushed call and matching result. A paced disconnect emits one wait and the first result before the failure, then exits 1. |
| M3-T06 | Fractional seconds reach the wait unchanged in both permitted and blocked actions. Negative, NaN, both infinities, an integer beyond the float timer range, booleans and nonnumeric text are exercised in construction. Missing or invalid CLI values yield usage, empty stdout and exit 2. Cancellation is synchronized at a pending test-controlled wait. The same cancellation escapes, the opened session closes, and the first call remains the final observed event, with no tool result, finish, or adapter return. |

## Coder working-tree preflight

Commands below ran from `app/` with Python 3.13.5 in the locked project environment. These were uncommitted working-tree checks. The separate orchestrator report records commands and results at the frozen candidate.

| Command | Observed result |
|---|---|
| `.venv/bin/python -m pytest -vv tests/agents tests/execution/test_fake_adapter.py -k m3` | Exit 0. 28 passed, 39 deselected in 0.22 s on the initial test preflight. |
| `PYRIGHT_PYTHON_CACHE_DIR=/tmp/s04-m3-pyright .venv/bin/pyright src/agent_playbook/agents/demo src/agent_playbook/execution/adapters/fake.py tests/agents tests/execution/test_fake_adapter.py` | Initial exit 1 with two `reportArgumentType` errors in the zero-delay adapter test. Pyright interpreted the generic `dict[str, float]` unpacking as potentially supplying floats for `result` and `disconnect_after`. Fixed with distinct omitted and explicit-zero constructor calls. Final rerun exited 0 with 0 errors, 0 warnings and 0 informations. |
| `.venv/bin/ruff format src/agent_playbook/agents/demo src/agent_playbook/execution/adapters/fake.py tests/agents tests/execution/test_fake_adapter.py` | Exit 0. Initial formatting changed three files. Final invocation reported seven files left unchanged. |
| `.venv/bin/ruff check src/agent_playbook/agents/demo src/agent_playbook/execution/adapters/fake.py tests/agents tests/execution/test_fake_adapter.py` | Exit 0. All checks passed. |
| `git diff --check` | Exit 0 with no diagnostics after the final preflight changes. |
| `.venv/bin/python -m pytest -q tests/agents tests/execution` | Final exit 0. 259 passed in 2.94 s, including 28 M3 cases and 231 pre-existing execution cases. |

Coder preflight was limited to the changed paths and agent/execution suites. The orchestrator owns the formal frozen-candidate verification, including the full gate, live demos, Atlas and release checks.
