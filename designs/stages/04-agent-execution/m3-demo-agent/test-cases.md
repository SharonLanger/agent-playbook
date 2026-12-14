# M3 proposed acceptance cases

Use the [Q33 invocation](design.md) and the production harness, adapter and mapper for the scripted cases. Use a supplied text stream for visible-output cases. Exercise the default quiet constructor separately. Q36 governs optional pacing.

| ID | Exercise | Observable assertion |
|---|---|---|
| M3-T01 · Q33/Q34 | Call `agent.run(request)` with the two-read example | The supplied stream shows start, the mapped text, two ordered call/result pairs and finish. The same call with `DemoAgent(harness)` yields completed status and writes nothing to stdout or stderr. The await returns the same completed `ExecutionResult` carried by finish. |
| M3-T02 · Q33/Q34 | Inject a fake configured with `disconnect_after=1`, then make the same call | The first result is visible and the await raises `ConnectionError`. The second call and finish are absent. The shell command reports the failure and exits 1. |
| M3-T03 · Q33 | Reuse the same role and two-read fake with the ordinary request and then a request that denies `read_file` on `docs/setup.md`. Use the fake's default outcome. | The first invocation completes. The second displays a failed tool result followed by normal finish and returns `FAILED` with the denial error. The changed settings reach the adapter through the public role method. |
| M3-T04 · Q33/Q34 | Change only the adapter supplied to the harness. Use a minimal test adapter with distinct text, a non-file tool call without an ID or path, and a known result with final text. | The same `DemoAgent` class and `run(request)` call work as before. The adapter receives the supplied request object, the stream displays the new text and tool name without inventing an ID, and the caller receives the adapter's result object and text. Use a test-local fixture or an existing suitable test double. |
| M3-T05 · Q36 | Watch the documented command once locally, then run the same scenario with zero delay | Progress reaches the terminal during the manual run and both runs produce the same outcome. Automated assertions use ordered observations and no wall-clock threshold. |
