# Standalone demo proposal

**Invocation (Q33).** The caller supplies an existing `ExecutionRequest`. The same agent method works with any compatible adapter selected when constructing the harness.

```python
request = ExecutionRequest(task="Read docs/intro.md and docs/setup.md.")
result = await agent.run(request)
```

On `DemoAgent`, the method delegates once:

```python
async def run(self, request: ExecutionRequest) -> ExecutionResult:
    return await self._harness.run(request, on_event=self.handle_event)
```

The existing harness sends the lifecycle events and invokes `adapter.run(request, on_event=handler)`. The selected adapter runs its loop, maps its messages and delivers shared events. For the local example the command assembles `DemoAgent(Harness(FakeAdapter(...)))` and supplies a two-read script. Its configuration determines the simulated actions. For a future native run the application injects the native adapter at that same point. SDK setup, native loop and native message translation belong in that integration.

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
```

These lines illustrate the proposed live display. The default fake returns `ExecutionResult(status=ExecutionStatus.COMPLETED, final_text=None, error=None)`. A Python caller can inspect the status directly. If the request denies the second read and the fake uses its default outcome, the caller receives `FAILED` with the adapter's error. The role preserves both results. The illustrative one-second pause is a local demo option under Q36.

**Controlled failure.** Adding `--disconnect` selects the same scenario with M2's `disconnect_after=1`. The first result is visible. The awaited call raises `ConnectionError`, the terminal shows the failure and the process exits with status 1. The second read, normal finish and returned result are absent. M2 already defines this behavior at the harness boundary. [Harness](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/harness.py) · [Fake adapter](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake.py) · [Mapper](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake_mapper.py)

The role belongs under `agents/demo/`. Q34 covers live presentation and whether the role needs a helper. Q36 covers timing. The [M3 board](decisions.md) records both open questions.
