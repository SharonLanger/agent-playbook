# S04.M2 design — discussion draft

## Behavior inherited from M1

| Owner | Behavior for M2 to exercise |
|---|---|
| Harness | Await `ExecutionStarted`, call `adapter.run(request, on_event=handler)` once, then await `ExecutionFinished` on normal return. The finish event and caller receive the same result object, including an unsuccessful result returned normally. |
| Fake adapter and mapper | Resolve each explicit tool, its required scopes and the requested model settings inside the invocation before starting the fake session. Translate scripted native messages using the concrete mapper and await deliveries in order. Keep prepared options local to the invocation. |
| Failure and cleanup | A start-handler failure prevents adapter invocation. An adapter or handler exception stops delivery and propagates after cleanup. Do not attempt finish after an exception or retry a failing finish handler. Preserve a primary failure and record secondary cleanup evidence according to D48/D62. Cancellation propagates. |

The [stage specification](../specifications.md) governs D42–D49, D62 and D75–D77. [M1 file-scope cases](../m1-contracts-models/test-cases.md) supply the fake preparation expectations, including omitted and empty settings. File operations, production telemetry, runtime-control hooks and native enforcement stay with their recorded owners. BC04 is pending in the [milestone plan](../milestone-plan.md).

## Independent runs on a shared fake

Under [D86](decisions.md#d86--reuse-a-configured-fake-across-independent-runs), the caller may reuse one harness and its injected fake whenever the same scenario fits. Each call passes its own request and handler. The fake prepares that request’s permissions, starts the script from its first action and keeps its position and any mutable mapping state local to that invocation. The harness routes events and the returned result to the corresponding run. A caller running the same role twice can supply two recording handlers to keep separate transcripts. A different script can use a separately configured fake. [M2-T05](test-cases.md#overlapping-runs-acceptance) exercises simultaneous calls on the same pair.

## Configurable simulated calls

**Approved · [D79](decisions.md#d79--configurable-simulated-tool-call-count).** Under [D84](decisions.md#d84--one-simulated-call-per-ordered-action), the author sets the planned call count by supplying one ordered action for each simulated tool call. The length of that sequence is the total. The same ordinary execution request can therefore demonstrate either two or five calls. On the successful path the fake emits its scripted provider messages, the mapper translates them, and the handler receives exactly one `ToolCallObserved` and one matching `ToolResultObserved` per call. The fake can use a tool repeatedly. Each scripted call supplies a distinct execution-local ID that its result repeats. The script produces repeatable output for the same setup and request.

Under [D87](decisions.md#d87--fake-setup-requires-an-action-sequence), the author must supply the action sequence when configuring the fake. Omitting it raises a setup error before any request or handler is involved. Under [D85](decisions.md#d85--an-explicitly-empty-action-sequence-is-valid), an explicitly empty sequence schedules zero tool calls. A reviewer can return a direct answer from the prompt even when the request permits reads. The fake still prepares the invocation and the harness delivers start and finish on normal return.

The count covers simulated actions after session preparation. Startup, text, finish and the number of available tools do not contribute to it. The shared request and harness take the existing M1 inputs. Failure and cancellation still stop delivery as specified above, even if the script has more actions. [M2-T06](test-cases.md#configurable-count-acceptance) checks the mapper path and observed pairs.

## Scenario-defined actions

**Approved · [D80](decisions.md#d80--scenario-selects-simulated-tools-and-order).** The scenario supplies the ordered actions. A request may permit both `read_file` and `edit_file` while a scenario uses only `read_file`. The examples below describe observable behavior. They leave the Python setup API open.

| Planned calls (sequence length) | Configured scenario | Tool names the handler observes on calls |
|---|---|---|
| 5 | Five reads | Five consecutive `read_file` calls |
| 10 | Five reads, then five edits | Five `read_file` calls followed by five `edit_file` calls |
| 10 | Alternate read and edit five times | `read_file`, `edit_file` repeated five times in that order |

Under [D81](decisions.md#d81--scenarios-describe-actions), the scenario author specifies actions such as five reads followed by five edits. The fake expands those actions into deterministic provider-shaped messages. The concrete mapper translates them and the adapter delivers the mapped events. A focused mapper test can also supply a single explicit result message with a missing call ID and observe `ToolResultObserved.tool_call_id is None`. See [M2-T08](test-cases.md#missing-call-id-acceptance).

Each call in a successful scenario produces its matching simulated result through the mapper. A scenario grants no tools or paths. The existing M1 preparation and permissions rules apply; these successful examples assume the request permits the scripted actions. [M2-T07](test-cases.md#scenario-selection-acceptance) checks order and the effect of making another tool available.

## Per-action payloads

Under [D82](decisions.md#d82--default-payloads-and-per-action-overrides), the fake supplies repeatable input and output by default. A scenario author can customize either side of one simulated action independently. For five reads, the third can report the path `docs/design.md` and return chosen text. The fake includes those values in the third call and result messages. The handler receives them through the concrete mapper, paired by the fake-generated ID. The other reads retain their default payloads. The request’s configured permissions still apply. [M2-T09](test-cases.md#per-action-payload-acceptance) checks this path.

## Final execution result

Under [D83](decisions.md#d83--default-success-and-optional-final-result), a scenario that runs to normal completion returns an M1 `ExecutionResult` with status `completed` by default. The scenario can supply an explicit result for that run. For example, after five successful reads the fake can return `failed` with an error explaining that the requested section was missing. The five tool results still report successful reads. On either normal return, the harness awaits `ExecutionFinished` and returns its result by identity. An earlier adapter or handler exception still propagates and skips finish. [M2-T01](test-cases.md#final-result-acceptance) covers the normal-return variants and M2-T02 covers exceptions.

## Simulated disconnect

Under [D88](decisions.md#d88--scenario-controlled-disconnect), a scenario may ask the fake to disconnect after a selected number of completed tool actions. Count a call/result pair when its matching result callback has returned. The fake then raises before delivering any further messages. For five reads with a disconnect after two, the handler observes two paired reads, the fake cleans up, and the caller catches the disconnect exception. The remaining three reads never start. There is no finish event or returned result on this path. Without a disconnect, the same five reads can complete normally with the D83 result. [M2-T02](test-cases.md#simulated-disconnect-acceptance) checks both runs.

## Choices for detailed design

[Q36 on the M2 board](decisions.md#open-questions) still needs the exact action setup syntax, the provider-shaped message and payload fixtures, and any default final text. Any upper limit on sequence length remains open. A seed, a delay and a fixed five-call default have no approval under D79.

Q30 still needs the exact constructor and harness entry-point declarations and the location of the concrete fake mapper. Q17 still needs the observations for startup and failure paths beyond the simulated disconnect. The approved placement is `execution/harness.py` with the fake under `execution/adapters/`. The public declarations, fixtures and M2 acceptance package still require review.
