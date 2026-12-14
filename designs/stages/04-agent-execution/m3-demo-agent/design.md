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

**Event handling (Q34).** Declare the role in `agents/demo/agent.py` as a concrete subclass of `Agent`. It depends on the injected harness and shared event, request and result types. The local entry point in `agents/demo/__main__.py` owns the concrete fake import, the script and disconnect configuration. Importing and constructing the role must work independently of the fake.

A Python caller constructs `DemoAgent(harness)` for quiet execution. The command constructs `DemoAgent(harness, output=sys.stdout)`. Both call the same method and receive the same execution semantics. With a supplied text stream, `async handle_event` writes and flushes progress as each shared event arrives. It displays start, produced text, a tool call's name and available ID, a tool result's status and available ID, and the returned status at normal finish. A call may additionally show a path when its input supplies one. Calls with other input shapes and events without an ID are displayable as received. The handler uses the supplied names, IDs and statuses and keeps no pairing table, counters or transcript. Keep these few cases in the method.

**Pacing (Q36).** Give only the concrete fake a keyword-only construction option, `delay_seconds: float = 0.0`. Accept finite nonnegative seconds including fractional values. Reject booleans and nonnumeric values as wrong types and reject negative or nonfinite numeric values as invalid. The module command reads `--delay SECONDS`, validates it before starting the run and passes it to the fake. Invalid CLI input reports a usage error and exits 2. Omitted and explicit zero skip the sleep entirely.

Inside the fake's existing action loop, deliver the mapped tool call and await the handler. For a positive delay, await `asyncio.sleep(delay_seconds)` before delivering that action's result. This applies once to each reached action, including a blocked tool result. There is no sleep for text, metadata, start or finish. Cancellation during a wait propagates through the existing cleanup path. The renderer, role, harness, mapper and shared request/settings have no pacing responsibilities.

**Local commands after implementation**

```sh
# Default: two reads at full speed
uv run --project app python -m agent_playbook.agents.demo

# Watch the same two reads over about 30 seconds
uv run --project app python -m agent_playbook.agents.demo --delay 15

# Observe the first successful read, then the controlled disconnect
uv run --project app python -m agent_playbook.agents.demo --disconnect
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

These lines illustrate the proposed live display. The default fake returns `ExecutionResult(status=ExecutionStatus.COMPLETED, final_text=None, error=None)`. A Python caller can inspect the status directly. If the request denies the second read and the fake uses its default outcome, the caller receives `FAILED` with the adapter's error. The role preserves both results. In the watch run the first tool call appears immediately after start and text. Its result and the second call appear around 15 seconds later. The second result and normal finish follow around 30 seconds after the first call. Normal completion exits 0.

**Controlled failure.** Adding `--disconnect` selects the same scenario with M2's `disconnect_after=1`. The first result is visible. The awaited call raises `ConnectionError`, the terminal shows the failure and the process exits with status 1. The second read, normal finish and returned result are absent. M2 already defines this behavior at the harness boundary. [Harness](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/harness.py) · [Fake adapter](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake.py) · [Mapper](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/app/src/agent_playbook/execution/adapters/fake_mapper.py)

The [M3 board](decisions.md) records Q33, Q34 and Q36. M3 ends at the standalone invocation. M4 owns workflow integration. Stage 05 owns native adapters.
