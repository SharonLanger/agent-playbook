# S04.M1 design — draft

This is a design working document. [Stage-wide approved choices](../decisions.md) and the [M1 boundary](../milestone-plan.md#s04m1--behavioral-contracts-and-typed-data) govern it. D54 approves construction-time schema validation and creation-error propagation. D55 selects standard validation exceptions with model/field/rule diagnostics. D56 approves deeply immutable event snapshots. D58–D62 refine the request, settings, immutable representation and exception diagnostics. See the current contract and open choices below. The [current decision reconciliation](../decisions.md#current-m1-decision-reconciliation--2026-11-26) distinguishes inherited approvals from the residual work.

## Goal and ownership

M1 makes incomplete concrete implementations detectable and makes event/request/result data importable independently of CrewAI, Langfuse and native SDKs. The application agent implements `Agent.handle_event`. A concrete adapter later implements `ExecutionAdapter.resolve_tool` and `ExecutionAdapter.run`, and a concrete mapper later implements `EventMapper.map`. A common harness will compose their behavior in M2. Native provider types remain inside adapters.

| Approved contract | M1 responsibility | Source |
|---|---|---|
| `Agent.handle_event(event: AgentEvent) -> None` | Required async role method. An explicit no-op is permitted. | D24–D26 |
| `ExecutionAdapter.run(request: ExecutionRequest, *, on_event: EventHandler) -> ExecutionResult` | Required async method. The adapter prepares this request’s native options inside the invocation before starting the provider. | [D26/D75](../specifications.md#preparing-tools-inside-run) |
| `ExecutionAdapter.resolve_tool(request: ToolRequest)` | Required before session start. D64 defines the frozen input shared with tool settings. D72 returns a typed adapter-owned binding. D73 raises one shared `ToolResolutionError` for an unknown tool or unsupported required scope. | [D63](../decisions.md#d63--tool-resolution-before-each-agent-starts) |
| `EventMapper.map(native_message) -> list[AgentEvent]` | Required mapper method, generic over native message type. | D26 |
| `EventHandler` | `Callable[[AgentEvent], Awaitable[None]]` signature. | D25/D26 |

The [specification](../specifications.md) records the initial five classes and fields. `ExecutionStarted` has no additional payload. `TextProduced` has `text_id` and `text`. `ToolCallObserved` has nullable `tool_call_id`, `tool_name` and optional input. `ToolResultObserved` has nullable `tool_call_id`, `output` and `status` of succeeded/failed/unknown. `ExecutionFinished` carries `ExecutionResult`. Result data has status of completed/failed/cancelled/indeterminate, final_text: str or None, and error: str or None as accepted in D36. D37 selects frozen dataclasses for shared event/result data, status enums, and a five-class union. D38 forbids fabricating a missing tool relationship.

D42–D49 constrain the later harness contract. It emits start before adapter invocation and finish on normal return, carries the same returned result, awaits event handlers sequentially, and propagates callback/adapter exceptions with the documented terminal and cleanup rules. M1 expresses only the contracts needed for M2 to fulfill those promises.

## Construction-time validation — approved D54

Every M1 data model validates its agreed schema during object construction. Validate all constraints decidable from the supplied data at that point: required/type rules, nested JSON values and any agreed value or cross-field invariants. Do not defer these checks until a harness or provider happens to use the object. Invalid construction raises to the caller; no invalid object or substitute result is returned and no silent coercion repairs the input.

For the already accepted fields, this means rejecting examples such as `TextProduced(text_id="text-1", text=42)`, a list supplied as `ToolCallObserved.input` (which requires a JSON object or None), or a native/non-JSON object nested in tool data. These are invalid-input test scenarios, not newly supported input types. Valid nullable values and `unknown` status retain D36/D38's meanings.

The eventual request/settings/permission schemas must follow the same construction-time rule once their fields are agreed. This decision does not invent field constraints, require filesystem/network/provider access during construction, or add D17's excluded tool/policy contradiction engine. Provider support and permission enforcement require later execution/integration evidence. Cross-event relationships cannot be validated from one object, and missing relationships must not be guessed.

Frozen event/result dataclasses remain approved; no new dependency or validation framework is selected. D56 adds deep snapshot immutability for events; exact container representation remains open. D55 selects TypeError for wrong types and ValueError for correctly typed values violating an agreed constraint. Messages identify the model, field and violated rule; caller-visible failure propagates. No custom validation exception is introduced. Exact formatting and multiple-error reporting remain open. M2 owns applying the existing D43–D49 execution/cleanup rules when creation errors escape an adapter or handler.

Traceability: G7/G8 and Q08 → D37/D54/D55 → construction-time rejection/propagation → M1-T05/T08/T09 → implementation step 3 and focused contract tests. Those tests remain planned, not executed.

### Validation exception examples — approved D55

A `TextProduced` constructed with `text=42` raises `TypeError`; its diagnostic identifies `TextProduced`, `text` and the requirement for a string. A correctly typed value violating a subsequently agreed constraint raises `ValueError`; the test matrix must use an actually agreed constraint, not invent a nonempty-string rule. Nested invalid data follows the same type/value distinction. Constructors do not wrap these errors in a custom schema exception.

## Immutable event snapshots — approved D56

All five event variants are immutable after successful construction, including nested tool input/output and the existing immutable result carried by ExecutionFinished. Construction must detach mutable input containers so later producer edits cannot alter the event. Consumers cannot add, replace or remove nested content through supported operations. This is an application data contract, not a security boundary against deliberate Python runtime bypasses.

Meaningful examples: construct an event from a dictionary containing a nested list and dictionary, then modify each original container; the event retains its original values. Attempts to modify the event's nested object/array fail and leave the snapshot unchanged. JSON meaning, array order, null and unknown evidence are preserved. D61 defines immutable storage and fresh JSON export. [D66](../specifications.md#event-payload-containers) selects dict/list input throughout event payloads and assigns native tuple conversion to the mapper. Helper placement/signature and mutation-error details remain to be finalized. D54/D55 still reject invalid data; freezing valid containers is not permission to coerce invalid input.

Schema evolution remains possible through reviewed fields and newly constructed instances. A future hook may read an immutable request and return a separate new response with additional context. That illustrates extension compatibility, not M1 hook behavior or a promise about any native SDK. Current EventHandler returns None; BC04 remains Pending and no hook fixtures or implementation are added.

Traceability: D37/D54/D56 → immutable validated snapshots → M1-T09/T10/T11 → implementation steps 3–4. Scope is event data; other model representations remain open.

## Boundary and proposed placement

The [milestone plan](../milestone-plan.md#s04m1--behavioral-contracts-and-typed-data) suggests `app/src/agent_playbook/agents/agent.py` and separate `execution/` contract and model files. The design agent will confirm precise module paths against current code and [project structure](../../../project-structure.md). Keep each behavioral ABC in its own file. Shared data classes may share an owner file. Focused tests belong in `app/tests/`.

M1 does not construct a harness, fake/provider adapter, demo role, workflow or runtime telemetry. Test-only concrete subclasses may exercise ABC signatures. M2 owns the working harness and fake adapter, M3 the demo role, M4 the CrewAI invocation, and Stage 05 native providers.

## Invocation contract

[D58–D62](../decisions.md#m1-invocation-settings-and-permissions) and the [specification](../specifications.md#m1-invocation-contract) define the behavior. A caller may supply just the task. Each default settings object is constructed independently. The four nested groups describe model, system, tools and permissions for that invocation. SDK imports and provider-specific mapping tables stay in later concrete adapters. Under [D76](../specifications.md#model-selection), `run` prepares the provider model from the requested tier and maps effort for that model. The harness supplies the portable request and callback. An unsupported explicit selection fails before native startup. The adapter ABC requires no additional model method. Tool resolution uses the separate required method accepted in D63.

Example request, in words: read a nested file under the docs root and edit a file under its drafts subdirectory without a human prompt. D68 represents the two scopes with file-tool entries carrying plain directory paths. The shared contract must carry the requested file scope and report an unsupported mandatory restriction before the provider starts. [Cross-runtime evidence and acceptance fixtures](../research/README.md#unattended-filesystem-scenario).

The harness emits `ExecutionStarted` and calls `run` once with the request and callback. Inside that call, the adapter resolves each explicit tool, validates all required scopes and keeps the resulting bindings and options local to the invocation. Preparation executes zero tools. If the coder completed but the reviewer's `raed_file` is unknown, or the reviewer’s `private/` denial cannot be enforced, `ToolResolutionError` escapes the reviewer's `run`. The workflow retains the coder's work. The reviewer starts zero native sessions, makes zero model calls and receives no `ExecutionFinished` (D42/D47). After successful preparation, the native runtime handles actual tool calls. M2 verifies sequence and invocation isolation with the fake. [D75 reviewer example](../specifications.md#preparing-tools-inside-run)

[D77](../specifications.md#whole-file-writes) gives `write_file` one meaning for a new or existing path in the configured scope. A successful call creates the file or replaces all of its contents. The coder supplies the path and new text during execution. The tool request in M1 carries only configuration. An agent author can expose `edit_file` for targeted changes.

### ToolRequest in the invocation

[D64](../decisions.md#d64--one-toolrequest-from-settings-to-resolution) approves one frozen dataclass with a string `tool_id` and `values: tuple[str, ...] | None = None`. Use the [reviewer settings example](../specifications.md#shared-tool-request) when implementing the contract. An explicit entry in `request.settings.tools.available` goes directly to `resolve_tool`. A future specialized tool can keep this call site and introduce typed options if needed.

[D65 event identifiers](../specifications.md#event-identifiers) follow D54/D55 at construction. Validate the supplied string for non-whitespace content and retain its original value. A missing tool call ID remains valid and a text ID is mandatory. M1-T04 exercises the constructors directly.

## Open contract choices

| Owner | Work before design lock |
|---|---|
| Approved M1 permission baseline | Apply [D68](../specifications.md#file-tool-scopes) to available and preapproved file tools. Use [D69](../decisions.md#d69--scoped-denial-entries) for scoped denial entries. [D70](../decisions.md#d70--edit-and-write-permissions-in-the-mvp) accepts a shared edit/write path policy. Apply [D71](../specifications.md#scoped-denials) to omitted or empty values on a file-tool denial. [D77](../specifications.md#whole-file-writes) settles creation and replacement. [D78](../specifications.md#file-deletion) assigns the deletion contract and native scope checks to Stage 05. |
| M1 contract design | Apply [D75’s tool preparation](../specifications.md#preparing-tools-inside-run) and [D76’s model selection](../specifications.md#model-selection). Finish the typed declarations, JSON export helper and diagnostic assertions. Apply D58–D62 defaults and D54/D55 validation. |
| M1 design owner | Obtain approval for the [proposed C01/Q12 ownership and path changes](../repository-updates.md#proposed-guarded-amendments-for-c01-and-q12). Complete the remaining declarations, test assertions and implementation steps. Reconcile requirements → decisions → assertions at a candidate commit for Sharon's approval. |
| M2 / Stage 05 | M2 verifies fake execution, sequence, cleanup notes and result identity. Each native integration later proves actual permissions, evidence mapping and unattended operation. |

The earlier D54–D56 sections record the choices open at those revisions. D58–D62 govern their answered portions. Blocking hooks, interactive control, runtime telemetry and real adapters retain their existing milestone boundaries.
