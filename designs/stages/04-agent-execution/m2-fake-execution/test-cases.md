# S04.M2 test cases — discussion draft

These draft IDs collect behavior already allocated to M2. Select fixtures and exact assertions during detailed design. The [M1 acceptance document](../m1-contracts-models/test-cases.md) retains the original scenarios.

| ID | Scenario | Observable evidence |
|---|---|---|
| M2-T01 | Normal return and mapping | A recording handler sees one start, ordered content/tool events from the fake mapper and one finish. A native message with no mapping adds no event. The caller and finish event receive the same result. Include an unsuccessful result returned normally. |
| M2-T02 | Handler or adapter raises | A start-handler failure prevents the adapter call. A midstream handler or adapter failure stops subsequent delivery. Finish is skipped after an exception and a failed finish handler is never retried. The caller observes the primary exception. |
| M2-T03 | Sequencing, cleanup and cancellation | Hold a callback until explicitly released and observe that subsequent delivery waits. Combine a primary failure with a cleanup fault and check the primary traceback and secondary note. Check cancellation propagation. |
| M2-T04 | Tools, permissions and model preparation | With an unknown tool, unenforceable scope or unsupported explicit model choice, verify failure before fake session startup. Exercise the [M1-T13/T16/T18/T19 follow-through](../m1-contracts-models/test-cases.md), including working-directory fallback, denials, model tier/effort and scoped write binding. Preparation executes zero tools. |
| M2-T05 | Overlapping invocations | Overlap two runs on the same adapter with different scopes. Inspect the options consumed at each fake session start. Each invocation receives its own scope and each explicit declaration is prepared once. |

The test recorder can show local delivery and fake state. Native permission and filesystem effects require separate Stage 05 evidence.
