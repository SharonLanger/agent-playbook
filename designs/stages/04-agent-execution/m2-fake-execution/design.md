# S04.M2 design — discussion draft

## Behavior inherited from M1

| Owner | Behavior for M2 to exercise |
|---|---|
| Harness | Await `ExecutionStarted`, call `adapter.run(request, on_event=handler)` once, then await `ExecutionFinished` on normal return. The finish event and caller receive the same result object, including an unsuccessful result returned normally. |
| Fake adapter and mapper | Resolve each explicit tool, its required scopes and the requested model settings inside the invocation before starting the fake session. Translate scripted native messages using the concrete mapper and await deliveries in order. Keep prepared options local to the invocation. |
| Failure and cleanup | A start-handler failure prevents adapter invocation. An adapter or handler exception stops delivery and propagates after cleanup. Do not attempt finish after an exception or retry a failing finish handler. Preserve a primary failure and record secondary cleanup evidence according to D48/D62. Cancellation propagates. |

The [stage specification](../specifications.md) governs D42–D49, D62 and D75–D77. [M1 file-scope cases](../m1-contracts-models/test-cases.md) supply the fake preparation expectations, including omitted and empty settings. File operations, production telemetry, runtime-control hooks and native enforcement stay with their recorded owners. BC04 is pending in the [milestone plan](../milestone-plan.md).

## Choices for detailed design

Start with Q36. For a reviewer summarizing a document, what is the smallest deterministic fake script that demonstrates a tool call, its result and the final execution result? Compare representative native message shapes against the existing research before selecting the fixture API. Record one decision at a time.

Then settle the harness entry point, fake construction and per-run mapper state (Q30), the fake mapper’s location, and which facts the tests must observe for startup, cleanup and failure (Q17). The approved placement is `execution/harness.py` with the fake under `execution/adapters/`. The public declarations, fixtures and M2 acceptance package still require review.
