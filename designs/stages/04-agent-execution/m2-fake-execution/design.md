# S04.M2 design — candidate for approval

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

**Approved · [D80](decisions.md#d80--scenario-selects-simulated-tools-and-order).** The scenario supplies the ordered actions. A request may permit both `read_file` and `edit_file` while a scenario uses only `read_file`. The examples below describe observable behavior. The candidate [construction API](#construction-and-defaults) supplies these actions.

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

## Construction and defaults

`execution/harness.py` owns `Harness(adapter)` and `async run(request: ExecutionRequest, *, on_event: EventHandler) -> ExecutionResult`. Preserve the generic adapter binding in typing. The harness awaits start, delegates once, awaits finish on normal return, then returns that same result. The caller supplies the handler for this run. The adapter owns preparation, stream consumption and release of any session it starts. Keep the harness provider-independent. D22 puts provider selection in application assembly. A test can assemble the pair directly. The standalone demo and application configuration have later owners.

`execution/adapters/fake.py` owns `FakeAdapter` and `FakeAction`. The concrete `FakeEventMapper` and its provider-shaped data belong in `execution/adapters/fake_mapper.py`. Only the fake imports those message types. Paths are relative to `app/src/agent_playbook/`.

```python
fake = FakeAdapter(actions=[FakeAction("read_file")])
harness = Harness(fake)
result = await harness.run(request, on_event=reviewer.handle_event)
```

- `FakeAdapter(*, actions, result=None, disconnect_after=None)` accepts a finite list or tuple of `FakeAction` values. Copy the sequence at setup. Omission raises `TypeError`. An empty sequence is valid. There is no arbitrary length limit. The fake starts each invocation at position one.
- `FakeAction(tool_name, *, input=…, output=…)` takes a nonblank tool name and optional M1-compatible JSON overrides. An omitted override uses its default. An explicit JSON null is supplied data. Snapshot caller-owned payloads at construction and build fresh provider messages per run, preserving M1 JSON validation, including deep acyclic input and cycle rejection. Mutating an original list or dictionary cannot change an existing script.
- The default file-tool input uses the fixture path `docs/example.md`. For a read it is `{"path": "docs/example.md"}`. A write also includes `"content": "example"`, and an edit includes `"old": "before"` and `"new": "after"`. The default successful output is the string `"<tool_name> completed"`. These are simulated payloads. Customizing a single action has no effect on sibling actions.
- The default final result is `ExecutionResult(ExecutionStatus.COMPLETED)` with absent final text and error. An explicit M1 result supplies the scenario’s normal outcome. Reject another result type at setup. Tool output and final answer remain independent. The disconnect setting is optional and otherwise must be an integer in `1..len(actions)`. Reject booleans and wrong types with `TypeError` and impossible positions with `ValueError` at setup. At the selected completed result, raise `ConnectionError`, including if it is the last planned action. If its callback raises first, that failure takes precedence.

## One read through the mapper

Use a valid request permitting `docs/example.md`. The fake generates the following sequence. Block names, IDs and strings below are deterministic fixture data. For longer scripts only the first assistant message includes the introductory text. IDs restart per invocation. For an empty script omit the assistant and result messages.

| Input or boundary | What the handler observes |
|---|---|
| Harness enters the run | `ExecutionStarted` |
| Fake session metadata message | Mapper returns an empty list |
| **One assistant message** containing completed text `text-1`, “Starting the scripted actions.”, followed by use `call-1`, `read_file`, `{"path":"docs/example.md"}` | `TextProduced` followed by `ToolCallObserved`, in two separately awaited deliveries |
| Result message for `call-1`, success, `"read_file completed"` | `ToolResultObserved` with the matching ID, output and succeeded status |
| Adapter returns its result after successful cleanup | `ExecutionFinished` carrying the caller’s result |

Represent the fake messages as a small typed union for metadata, an assistant message with ordered blocks, and a tool result. Each block carries the evidence the mapper needs. A result message may omit the call ID and may report success, failure or unknown status. A terminal return is an adapter outcome. Do not map it a second time as text or finish. An unrecognized metadata notification is ignorable. Invalid evidence in a known block follows M1 construction errors and aborts delivery of that message. The mapper’s established output is a list of shared events, and the adapter awaits each item before continuing. A future provider can map different native types through the same M1 contract.

## Preparing the fake invocation

Capture the effective working directory at entry to each run. Use an explicit absolute working directory as supplied, or anchor a relative one to the invocation-start process directory. Pass each explicit M1 declaration unchanged to `resolve_tool` once per declaration occurrence across availability, preapproval and denials. The fake binding carries the tool ID and declared scopes. Materialize relative scopes against this invocation’s base when assembling the session options. Independent calls to `resolve_tool` need no running session. Bindings, task, system instructions, selected model and effort, and permission lists stay local. Supply the snapshot to the fake session at startup. Use the provider defaults only when the corresponding M1 value requests them.

For the deterministic profile, default availability comprises read, edit and write under the effective working directory. An empty available tuple exposes zero tools. Omitted or empty path values on a file declaration select the recursive effective root. A missing outer preapproval or denial grants or denies nothing by itself. File scopes match exact files and directory components match descendants. Use virtual fixture paths, normalize relative segments such as `.` and `..` against the invocation base, then compare whole path components on both sides. This calculation is lexical and requires no project-file access. Avoid prefix matches such as `docs-old` under `docs`. The fake never opens or changes a project file. Model tiers select distinct fixed fake model names (`fake-low`, `fake-medium`, `fake-high`); each normally supports low, medium and high effort. Preserve additional instructions alongside the fake’s defaults.

Simulate checks against the options actually supplied to the fake session. Available reads within scope may proceed by default. Simulated edits and writes require matching auto-approval. A matching denial wins. A blocked simulated attempt reports a failed tool result without performing the action. Later permitted scripted actions can still run. If no explicit result was supplied, treat blocked scripted work as required and return a failed result with a reason. An explicit scenario result can represent a task that succeeded using a permitted alternative. It never turns the denied tool result into a success. A configured disconnect reached after a completed pair takes the D88 exception path before a normal result can return. A missing usable file path cannot authorize an operation. Keep declared availability, approvals and denials distinct. These deterministic provider defaults and virtual-path fixtures define no native provider policy.

An unknown declared tool or a mandatory scope the configured fake cannot support raises M1’s `ToolResolutionError` before the session starts. A missing model/effort mapping also fails before startup (a descriptive `ValueError` is sufficient for this fake). Identify the tool request, reason and adapter in tool errors. The calling role, which knows its own identity, can add its label to the same exception with `add_note` and re-raise. Exercise this in a test role at the invocation boundary. Never infer role identity from prompt text or a shared adapter instance. Use test-local capability fixtures for unsupported mappings and restrictions. The real-provider capability, filesystem and permission checks belong to Stage 05.

## Failure and cleanup evidence

Use an invocation-local recording handler and test-only instrumentation around preparation, session start, message delivery and session cleanup. Record the inputs actually consumed and callback/cleanup order. Keep the normal public return type and handler signature. A start callback that raises leaves the adapter unentered. After successful session acquisition, release the session exactly once on normal return, disconnect, handler failure or cancellation. If only cleanup fails, its exception reaches the caller before finish. If cleanup also fails during an earlier exception or cancellation, retain the primary exception and traceback, and attach the formatted secondary cleanup diagnostic as an exception note under D48/D62. Finish runs after successful adapter return. A failing finish callback propagates once.

The implementation uses deterministic synchronization points in tests, including a pause after preparing options and before session startup. This complements the pause during callback delivery. Together they check isolation on both sides of the native-session boundary. [Acceptance cases](test-cases.md#preparation-and-lifecycle-evidence)

## Approval boundary

The milestone-local choices are specified for package review. Q30’s later application configuration and native session lifetime, Q17’s production logging, and BC04’s potential hooks remain with their existing owners. Future providers may choose their own transport, batch layout, model mapping and capability evidence. The shared request, callback, event vocabulary and abstract contracts require no amendment for M2.
