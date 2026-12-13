# Standalone demo proposal

**Task.** Read the virtual notes `docs/intro.md` and `docs/setup.md`, then tell the caller how many reads succeeded. The demo entry point constructs a `FakeAdapter` with two ordered `read_file` actions, puts it in the existing `Harness`, and injects the harness into a `DemoAgent`. The role constructs an `ExecutionRequest` for the fixed task and awaits `harness.run(request, on_event=self.handle_event)`.

**Proposed local run from the repository root**

```sh
uv run --project app python -m agent_playbook.agents.demo --delay 1
```

```text
DemoAgent started
Starting the scripted actions.
call-1  read_file docs/intro.md
call-1  succeeded
call-2  read_file docs/setup.md
call-2  succeeded
Finished  completed
Reads succeeded  2
```

The first seven lines come from the role's handling of shared events. The last line comes from the returned report. The fake supplies the two paths and uses virtual tool outputs. The caller needs no fixture files or services. In this example the one-second pause occurs at each displayed tool call before its result appears.

Under the recommended Q33 option, `report = await agent.read_demo_notes()` returns a typed `ReadReport` with `status=ExecutionStatus.COMPLETED`, `reads_succeeded=2` and `error=None`. Use the returned execution result for overall status and error. Count successful read results observed during this invocation. For example, a normally returned failed outcome retains its failed status even if an earlier read succeeded. Q33's other option returns the existing `ExecutionResult` directly.

**Controlled failure.** Adding `--disconnect` selects the same scenario with M2's `disconnect_after=1`. The first result is visible. The awaited call raises `ConnectionError`, the terminal shows the failure and the process exits with status 1. The second read, normal finish and returned report are absent. M2 already defines this behavior at the harness boundary. [Harness](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/harness.py) · [Fake adapter](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake.py) · [Mapper](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake_mapper.py)

The role belongs under `agents/demo/`. Q34 covers progress delivery, invocation-local observation state and helper placement. Q36 covers timing. These details and Q33 are open on the [M3 board](decisions.md).
