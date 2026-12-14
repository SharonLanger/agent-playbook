# Agent Playbook — Execution Decision Board

> **DO NOT MERGE PR #45 — MERGE LAST, AFTER ALL STAGE 04 IMPLEMENTATION PRs.** This is the ongoing design workspace. Keep it open through every milestone; reconcile final documentation after the entire Stage 04 implementation is accepted and merged, then merge this PR only with Sharon's explicit final authorization. Individual design/milestone approval does not authorize merging it.

Revision: 58 · Updated: 2026-12-14 · Owner: Sharon
Companion: [Specifications](specifications.md) · [M2 decision board](m2-fake-execution/decisions.md)

The [M1 alignment checkpoint](#m1-alignment-checkpoint--2026-11-25) records the resumed detailed design in PR #72. The [November 21 checkpoint](#scope-and-methodology-checkpoint) retains the earlier scope/status record. Dated checkpoints retain the evidence and open questions from their revision.

**M1 accepted.** Sharon approved the M1 design, tests and plan at [915e5228](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) and accepted [#73](https://github.com/SharonLanger/agent-playbook/pull/73), merged into `main` at [0cb2184e](https://github.com/SharonLanger/agent-playbook/commit/0cb2184ecf5ea2a71158321d48c54214394c1fae). [Architecture](../../architecture.md#system-structure) assigns native-message mapping and role delivery to execution. [Project structure](../../project-structure.md#runtime-components) places `agents/` beside `execution/`. These amendments resolve C01/Q12. D24–D78 and milestone boundaries retain their approved meanings.

The [accepted M1 package](m1-contracts-models/README.md#milestone-status) is the authority for the M1 portion of Q01/Q02/Q04/Q08/Q10/Q18/Q25/Q26. It pins the declarations, validation and export rules, five event types, settings, and tests. D68 supersedes D67’s empty path rule and D75 supersedes D74’s binding handoff. Historical proposals and dated work lists below preserve the alternatives considered. [M2](milestone-plan.md#s04m2--common-wrapper-and-deterministic-execution) owns running these contracts with a fake.

**M2 accepted.** Sharon approved the [M2 design, test cases and implementation plan](https://github.com/SharonLanger/agent-playbook/tree/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution) and accepted [#76](https://github.com/SharonLanger/agent-playbook/pull/76), merged into `main` at [4a199732](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69). The [M2 board](m2-fake-execution/decisions.md#open-questions) closes its portions of Q17, Q30 and Q36. M3 owns the role’s task entry and result (Q33), handler organization (Q34) and optional demo timing (Q36).

## M3 standalone DemoAgent

Sharon accepted [#78](https://github.com/SharonLanger/agent-playbook/pull/78), merged into `main` at [9f95ad5b](https://github.com/SharonLanger/agent-playbook/commit/9f95ad5b7bf4bba84a4fc5ed968f8cc7f8c63fb5). The [M3 board](m3-demo-agent/decisions.md) resolves Q33, Q34 and the demo portion of Q36 for this role. The [M3 acceptance record](m3-demo-agent/README.md#milestone-status) links the approved package, documented commands and final review. M4 owns the maintained workflow integration.

## D80 — scenario selects simulated tools and order

[Original decision and approval on the M2 board](m2-fake-execution/decisions.md#d80--scenario-selects-simulated-tools-and-order).

## D79 — configurable simulated tool-call count

[Original decision and approval on the M2 board](m2-fake-execution/decisions.md#d79--configurable-simulated-tool-call-count).

## D78 — defer portable file deletion to Stage 05

2026-12-03 · Revision 51 · **Approved by Sharon.** Stage 05 will design the portable deletion contract and verify scoped deletion with a real adapter. D51 still requires the eventual coder to remove obsolete files. Stage 04 defines no standard `delete_file` operation, deletion-specific data or implicit deletion grant through `write_file` or `edit_file`. D64’s general-purpose string tool ID stays extensible. D73 still governs a request the selected adapter cannot support.

**Reason and alternative.** Defining `delete_file` now would let workflow authors declare deletion early. Claude can delete via its shell and OpenCode can delete through a patch, both of which may permit additional operations. Sharon chose to design the portable grant alongside the first native implementation where its actual scope can be verified. No shell or patch tool is selected by this decision. [Claude tool reference](https://code.claude.com/docs/en/tools-reference) · [OpenCode tools](https://opencode.ai/docs/tools) · [Stage 05 handoff](milestone-plan.md#deletion-handoff-to-stage-05--2026-12-03)

## D77 — whole-file writes

2026-12-03 · Revision 50 · **Approved by Sharon.** `write_file` takes the full contents of the intended file at tool-call time. A successful call creates a missing file or replaces all contents of an existing file. `edit_file` is the targeted-change operation. D68–D71 govern paths, preapproval and denial in both cases. `ToolRequest` still configures which tool and scope are available before the session. Actual calls go through the native runtime under D75.

Sharon chose Claude’s behavior after comparing three options. A create-only write would protect existing files but prevent regenerating an output at the same path. Separate create and overwrite grants would support finer permissions, at the cost of defining and enforcing an additional distinction across adapters. The selected meaning lets the coder regenerate a complete file in its authorized directory. Native prerequisites, such as reading an existing file when required, apply to the actual call.

Claude documents a whole-file Write and a targeted Edit. OpenCode documents the same distinction. AgentDock provides the architectural reference for keeping native launch and event mapping with the adapter. At D77, deletion was a separate open question under D51. [D78](#d78--defer-portable-file-deletion-to-stage-05) assigns it to Stage 05. [Claude tools](https://code.claude.com/docs/en/tools-reference#write-tool-behavior) · [OpenCode tools](https://opencode.ai/docs/tools) · [AgentDock adapters](https://docs.agdc.dev/developer/agent-adapters) · [Specification](specifications.md#whole-file-writes) · [Acceptance cases](m1-contracts-models/test-cases.md#m1-t19--whole-file-writes)

## D76 — model selection inside run

2026-12-03 · Revision 49 · **Approved by Sharon.** Each adapter translates D59’s model tier and effort while preparing an invocation inside `run`. It selects its native model for the tier, maps the requested effort for that model and uses those settings for the session. A reviewer can request medium tier with high effort using the portable settings alone. If the adapter cannot honor an explicit requirement, it reports the incompatibility before native startup. The method used internally is an adapter implementation choice.

A public `resolve_model(...)` method would let a workflow preview the native selection before a run. The current harness has no use for a model preview, and the adapter already has the requested tier and effort when it prepares the session. Sharon approved keeping this translation inside `run`. This answers the open D59 declaration question. D63’s required tool resolver and D75’s single harness call continue to apply. [Specification](specifications.md#model-selection) · [M1-T18](m1-contracts-models/test-cases.md#m1-t18--model-selection)

## D75 — prepare tools inside the adapter invocation

2026-12-03 · Revision 48 · **Approved by Sharon.** The harness calls `await adapter.run(request, on_event=handler)` once per invocation. Inside `run`, the selected adapter resolves each explicit tool individually, checks every requested permission scope and builds the provider options before starting the native session. D63's required `resolve_tool(ToolRequest)` remains callable without a session. Its D72 typed binding stays local to the invocation. The adapter uses the prepared options once, including when two invocations overlap on the same adapter instance.

**Why the decision changed.** In the reviewer example, the harness had no use for a prepared Claude `Read` binding except to pass it back to the adapter that created it. Local variables provide the isolation that motivated D74. Sharon preferred the single call and approved it after walking through a misspelled tool and a permitted read. D74’s explicit argument and D64’s harness-to-resolver call sequence are superseded. The D64 request type and D68–D71 scope rules still apply.

A well-formed `raed_file` request raises D73’s `ToolResolutionError` from inside `run`. The caller receives the agent, adapter, offending request and reason. Native session starts, model calls and tool executions are all zero. D42’s `ExecutionStarted` marks the harness attempt. D47 suppresses `ExecutionFinished` on this exception. With valid settings, preparation maps tool declarations without executing a file read. The native runtime checks and executes actual calls during its loop. M2 verifies the sequence with a fake. Stage 05 verifies native enforcement. [Specification](specifications.md#preparing-tools-inside-run) · [M1 and M2 acceptance cases](m1-contracts-models/test-cases.md)

## D74 — passing resolved tools to an adapter

2026-12-03 · Revision 47 · **Approved at this revision. Superseded by [D75](#d75--prepare-tools-inside-the-adapter-invocation).** The harness passes the results of D72 resolution to the selected adapter as a required keyword-only argument: `await adapter.run(request, resolved_tools=bindings, on_event=handler)`. Bindings belong to the invocation that prepared them. The role still supplies its portable request and handler to the harness. If resolution fails, D73 propagates the error before this call.

**Reason and alternative.** Passing the bindings explicitly keeps them local even when two invocations use the same adapter concurrently. A `PreparedExecution` wrapper could carry multiple prepared values later. For the current handoff it would introduce another class and construction step. D74 amends the adapter call in D26. The previously recorded two-argument adapter examples are historical. The concrete binding type belongs to the adapter, and the collection’s precise Python type annotation remains a detailed declaration choice. [Specification](specifications.md#passing-resolved-tools-to-run) · [Planned contract and isolation cases](m1-contracts-models/test-cases.md).

## D72 — successful tool resolution

2026-12-03 · Revision 46 · **Approved by Sharon.** `resolve_tool(request)` returns a typed binding owned by the selected adapter. For a request to read `docs`, the binding is the adapter's prepared configuration for that tool and scope. The harness treats it as opaque. The role and its portable `ExecutionRequest` need no knowledge of native fields.

Returning just a native name would leave path translation for a second step. A shared result schema would require M1 to predict fields across providers before implementing either one. The adapter-owned type lets each provider prepare its configuration once. D74 briefly passed that binding through the harness. D75 keeps the binding inside the adapter invocation. [Specification](specifications.md#tool-resolution-outcomes) · [Planned tests](m1-contracts-models/test-cases.md).

## D73 — unsupported tool resolution

2026-12-03 · Revision 46 · **Approved by Sharon.** Raise one shared `ToolResolutionError` when a well-formed request names an unknown tool or when the selected adapter cannot enforce its required scope. Under D63 the error reaching the caller identifies the agent, adapter and offending request, explains the reason, and prevents that agent's session and model calls from starting.

A plain `ValueError` would make it hard for callers to recognize a provider capability failure. One named exception covers both causes without requiring separate classes for tool IDs and scopes. D54/D55 still govern invalid data at construction. Reporting the reason does not prescribe an exception base class, reason enum or how the invocation supplies the agent name. [Specification](specifications.md#tool-resolution-outcomes) · [Planned tests](m1-contracts-models/test-cases.md).

## D71 — default scope of a file tool denial

2026-12-03 · Revision 45 · **Approved by Sharon.** For a read, write or edit entry in `PermissionSettings.disallowed`, omitted `values`, explicit `None` and `()` all deny that tool throughout the effective working directory, including its subfolders. Use the invocation’s configured working directory when supplied, otherwise the process working directory at invocation start. An empty outer `disallowed=()` adds zero explicit denials. Paths outside the root are evaluated under the rest of the effective policy.

This gives each explicitly listed file tool the same path interpretation across availability, preapproval and denial (D68–D69). Interpreting an empty path tuple as zero denied paths would silently discard the listed restriction. Removing that entry from the list expresses the absence of that denial. D60 gives an explicit denial precedence over a matching preapproval, and D63 requires the adapter to reject an unenforceable scope before the agent starts. [Specification and example](specifications.md#scoped-denials) · [M1-T13](m1-contracts-models/test-cases.md).

## D70 — edit and write permissions in the MVP

2026-12-03 · Revision 44 · **Approved for the MVP.** Sharon accepts treating edit and write alike when defining where an agent may change files. The agent author chooses which tools to expose and may give both the same allowed and denied folders. Reading remains a separate permission. The tools keep their own operations: an edit can replace selected text and a write can supply the whole file. Giving an agent one of these tools does not expose the other.

This lets the common coder configuration use Claude’s documented shared path rules (D69). For example, a coder with both tools can change files under `src` while both are denied under `src/generated`. Implementing separate per-operation filesystem controls to support this case would duplicate the native policy. D63 still requires the adapter to reject an explicitly requested boundary it cannot enforce before the agent starts. This decision settles the permission question only. [File tool scopes](specifications.md#file-tool-scopes) · [Acceptance case M1-T13](m1-contracts-models/test-cases.md).

## D69 — scoped denial entries

2026-12-03 · Revision 43 · **Approved representation.** Sharon confirmed “we'll use tool request” for `PermissionSettings.disallowed`. Reuse D64’s frozen `ToolRequest` so a workflow can name a tool and an explicit file or recursive folder. A list of names alone cannot express the example of preapproving edits under `src` while denying edits under `src/generated`. An empty outer denial list adds zero denials. D60 already gives explicit denial precedence. [D71](#d71--default-scope-of-a-file-tool-denial) subsequently confirmed the working-directory default for omitted or empty path values on a listed file tool. D68 settled those defaults for availability and preapproval.

**Provider evidence.** With the working directory at the project root, the Claude Python SDK accepts `allowed_tools=["Edit(/src/**)"]` and `disallowed_tools=["Edit(/src/generated/**)"]`. Claude checks matching deny rules before ask and allow rules. The adapter translates the entries and the runtime enforces them. Claude applies that path rule to both Edit and Write. Independent path permissions for these operations cannot be expressed with those rules alone. Playbook’s existing D63 preflight rejects a required distinction the adapter cannot enforce. Stage 05 owns the live acceptance test. [SDK permissions](https://code.claude.com/docs/en/agent-sdk/permissions) · [File permission rules and coverage](https://code.claude.com/docs/en/permissions#read-and-edit) · [M1-T13](m1-contracts-models/test-cases.md).

## D68 — file tool scopes and preapproval

2026-12-03 · Revision 42 · **Approved by Sharon.** Both `ToolSettings.available` and `PermissionSettings.auto_approved` accept the frozen `ToolRequest` from D64. For a read, write or edit entry, each string denotes a path. A file selects that file alone. A directory selects the entire subtree without a wildcard. Resolve relative paths from the invocation’s effective working directory. Omitted values, `None` and `()` all select that directory recursively. Other tools define their own value semantics.

Availability defines where the requested tool may operate. Preapproval authorizes calls within that boundary to run without asking. A wider preapproval cannot expand availability or override a denial. Sharon explicitly confirmed that an empty path tuple on a preapproved edit covers the working directory recursively, subject to those limits. D60 still applies to the outer collections: `available=()` exposes zero tools and `auto_approved=()` preapproves zero calls explicitly. The provider resolves ordinary calls under the effective policy and any call that still needs a human is denied.

**Alternative and reason.** D67 originally made empty read values grant zero paths. Sharon chose one useful default across all three file operations and both lists. A workflow author can omit the tool from an explicit available list to withhold it. Native adapters must reject an unenforceable required scope before starting the agent (D63). M1 defines configuration only. [Specification and example](specifications.md#file-tool-scopes) · [Acceptance case M1-T13](m1-contracts-models/test-cases.md).

## Claude file tools as the MVP reference

2026-12-02 · Revision 41, clarified 2026-12-03. Claude’s handling of tools, permissions, events and execution is a design reference across adapters. The earlier entry inferred a preference about which provider to build first. Sharon clarified that the choice of reference expresses no build order. Stage 04 uses the deterministic fake. The [Stage 05 roadmap](../../roadmap.md#stage-05--native-agent-integration) leaves the native integration order open.

| Proposed Playbook ID | Claude tool | Operation to map |
|---|---|---|
| `read_file` | `Read` | Read the contents of a file. D68 governs the Playbook path scope. |
| `write_file` | `Write` | Supply the whole file: create it, or overwrite its existing contents. |
| `edit_file` | `Edit` | Replace matching text for a targeted change. |

The earlier create/edit/delete permission split was a proposal. The Claude example illustrates how each adapter can map a shared request to a native operation. The table illustrates the proposed mapping. D68 defines file and directory scopes for all three operations. D70 accepts a common path policy for edits and writes. [D77](#d77--whole-file-writes) subsequently approved the meaning of a whole-file write. D78 assigns deletion to Stage 05. Claude evaluates Write and Edit paths using its Edit permission rules, so a tool name alone cannot establish a distinct path guarantee. D63 requires rejection before the session starts if the adapter cannot enforce a requested scope. [Claude tool reference](https://code.claude.com/docs/en/tools-reference) · [Claude file permission rules](https://code.claude.com/docs/en/permissions#read-and-edit).

## D67 — default read scope

2026-12-02 · Revision 40 · **Historical approval. [D68](#d68--file-tool-scopes-and-preapproval) supersedes the empty-tuple rule and extends the scope to write and edit.** Sharon chose a useful default for an explicitly selected `read_file` tool and accepted the distinction between omitted and empty values.

- `ToolRequest("read_file")` and `ToolRequest("read_file", None)` request recursive reads under the invocation's effective working directory. Use `SystemSettings.working_directory` when configured. Otherwise use the Playbook process's current working directory at invocation start.
- `ToolRequest("read_file", ())` grants this tool zero readable paths. An adapter that cannot honor the requested scope rejects the invocation before the agent starts (D63).
- Requiring explicit paths for every read would make a common reviewer setup more verbose. Treating an empty tuple as the default would silently broaden an explicitly empty grant. The directory default applies to this tool. D60 still governs the available tool collection, approvals and denials.

This decision leaves the syntax of explicit path patterns and the meaning of edit, create and delete open. M1 represents the two requests; later adapter integration verifies the effective access. [Specification](specifications.md#default-read-scope) and [planned tests](m1-contracts-models/test-cases.md).

## D66 — JSON containers for event payloads

2026-12-02 · Revision 39 · **Approved.** Sharon selected Option A for tool-call input and tool-result output. The provider mapper supplies JSON-shaped Python data when constructing an event. Objects are dictionaries with string keys and arrays are lists at every nesting level. A tuple reaching the event constructor raises `TypeError` under D54/D55. If a provider tuple represents an array, the mapper converts it to a list before construction.

Both options discussed produce the same immutable snapshot for the reviewer. Accepting tuples in the event constructor would save that conversion for some adapters. Keeping it in the mapper gives all adapters the same constructor contract and keeps native data conversion in one place. D61 governs snapshot storage and export. `ToolRequest.values` is configuration with its own tuple contract under D64.

[Specification and example](specifications.md#event-payload-containers) · [Planned case M1-T14](m1-contracts-models/test-cases.md). This decision refines the existing M1 data contract. This choice entered the subsequently [approved M1 package](m1-contracts-models/README.md#milestone-status).

## D65 — event identifier validation

2026-12-02 · Revision 38 · **Approved.** Sharon confirmed that the provider supplies a tool call ID when available and accepted any string containing at least one non-whitespace character, including a numeric-looking string. This applies to `TextProduced.text_id` and to supplied `tool_call_id` values on `ToolCallObserved` and `ToolResultObserved`.

The event constructor preserves valid IDs verbatim. A blank string raises `ValueError`; a value of the wrong type raises `TypeError` under D54/D55. An absent tool call ID remains `None` under D38/D61. A text ID is required. During a run the mapper constructs the event and a validation error propagates before the handler can receive it. Direct constructors in M1 tests enforce the same rule.

**Reason and alternatives.** A UUID, hash or decimal format requirement would exclude otherwise valid provider IDs. Trimming or numeric conversion could collapse distinct IDs such as `"007"` and `"7"`. A separate check in the harness would duplicate the construction-time contract and miss direct callers. The rule concerns observed event fields. Tool configuration IDs and native SDK mapping details have their own contracts.

Q01 is answered for ID string validity. Native correlation evidence remains with each Stage 05 adapter. See the [shared specification](specifications.md#event-identifiers) and [M1-T04](m1-contracts-models/test-cases.md). This design clarification fits M1's existing validation boundary.

## D64 — one ToolRequest from settings to resolution

2026-12-02 · Revision 37 · **Approved.** Sharon asked for one representation when configuring an agent and when resolving its tools. He approved the frozen dataclass shown in the reviewer example and asked to lock that choice.

An explicit entry in `ToolSettings.available` is a `ToolRequest(tool_id: str, values: tuple[str, ...] | None = None)`. D64 originally assigned the call to the harness. Under D75 the adapter passes that same entry to `resolve_tool(request)` inside `run`, before the native session starts. Each tool defines the meaning of its values. They describe the invocation's tool configuration. The model supplies arguments to an actual tool call later. D60 still distinguishes tool availability, automatic approval and access enforcement.

| Alternative discussed | Reason for the choice |
|---|---|
| Positional pair or dictionary keyed by tool ID | Named, typed fields make one entry readable to workflow and adapter authors and remove the need for an intermediate conversion. |
| A dedicated request class for every tool | A single class covers the current configuration. A future tool with named options or additional validation could introduce a specialized request at the same call site. |

**Open at D64.** D68 now settles read/write/edit path values for available and preapproved tools. D72/D73 settle the resolver’s outcomes. D75 settles where the adapter consumes the binding. Other tools’ defaults and remaining operation details are open. [D76](#d76--model-selection-inside-run) subsequently settled model resolution. The example uses an immutable tuple in Python. It selects no YAML syntax, list-input overload, tool catalog or provider mapping. This approval applies to the request type within M1. The full design/test/plan remains draft. See the [specification](specifications.md#shared-tool-request) and [planned acceptance](m1-contracts-models/test-cases.md).

Changed Markdown references, the Python examples and M1-T17 traceability were checked. Atlas reported the stale generated index already recorded for D63. This decision changes design prose only and keeps the existing Atlas entries and public product documentation applicable.

## D63 — tool resolution before each agent starts

2026-12-02 · Revision 36 · **Approved by Sharon for the MVP.** A workflow can start immediately. Just before each agent starts, the execution layer checks every explicitly requested tool and its required scope with that agent's selected adapter. Standalone invocations use the same check. Only a successful check permits the adapter to start the agent session.

The workflow refers to a tool by a Playbook string ID. Every execution adapter implements one `resolve_tool(request)` method. It maps a supported request to the provider binding and reports an explicit error for an unknown tool or a required scope it cannot enforce. The failure identifies the agent, adapter and offending tool or restriction, propagates to the caller, and stops the workflow on its existing failure path. The rejected agent makes zero model calls. Work already completed by earlier agents stands.

| Alternative considered | Disposition and reason |
|---|---|
| Check every agent before starting the workflow | Deferred. It could save earlier work when a later adapter is incompatible. Checking at each invocation keeps the MVP independent of a complete workflow plan. The resolver can be called before a session exists, so the same check can be reused later. |
| Require an adapter method for each tool | Use one resolver so adding an optional tool does not force unrelated adapters to change. Every adapter must explicitly handle requests it cannot fulfill. |
| Discover incompatibility on first tool use | Checking before the agent starts also covers a declared tool the model never calls. |
| Add version constraints now | Future option. This decision introduces no version field or compatibility policy. |

D63 extends D26's execution adapter with one required method. D54/D55 still govern construction-time data validation. D60 still governs tool defaults, approval, denial and native enforcement. EventMapper continues to translate observations. At this checkpoint the request, binding, error and permission scope types were open. D64 subsequently settled the input request. A tool catalog, native spellings, and an additional mapper ABC have no approval here. M1 specifies the contract, M2 exercises it with the fake, and Stage 05 proves each native mapping. See [M1 acceptance cases](m1-contracts-models/test-cases.md).

The approval applies to the per-agent proposal immediately preceding Sharon's instruction to log it. Milestone boundaries, Atlas navigation and stage status stay the same. Public guides describe executable features and need no update for this design decision.

## M1 invocation settings and permissions

2026-12-01 · Revision 35 · D58–D62. Sharon accepted the request/settings structure, the medium defaults and unattended behavior, then authorized recording the three discussed design bundles after reviewing their Python classes and recursive permission example. The decisions below record that scope. The proposed API spellings and native acceptance evidence remain separate.

| Decision | Accepted behavior | Alternatives and reason |
|---|---|---|
| D58 · One invocation | `ExecutionRequest(task, settings=ExecutionSettings())` describes one invocation, possibly spanning many native tool/model turns. Require nonblank task text and preserve the supplied valid text. Ordinary frozen dataclasses hold four typed groups, `model`, `system`, `tools`, and `permissions`, with defaults. Validate at construction under D54/D55. Use immutable members or detach inputs so callers can safely reuse a configuration. Constructors and methods may evolve. | A flat settings object mixes task, configuration and authorization. An unrestricted JSON extras bag loses validation. A hierarchy of settings ABCs adds responsibilities we do not need. Use a separate class/file for each settings group. |
| D59 · Model and effort | Two independent three-value choices (low/medium/high), each defaulting to medium. Every adapter supplies a default mapping from model tier to its native model/version and from selected model plus effort to a supported native setting. Report an unsupported explicit requirement. | Raw provider strings couple each workflow to a provider. Central model catalogs, user overrides, cost optimization and discovery are deferred. The adapter owns translation per D21. The earlier `resolve_model(...) -> ResolvedModel` proposal would support selection previews. [D76](#d76--model-selection-inside-run) settles the declaration question in favor of translation inside `run`. |
| D60 · System, tools and permissions | Optional working directory defaults to the caller's current directory, resolved before execution. Additional instructions supplement provider defaults. Omitted available tools means provider default tools, an explicit empty collection means none. Automatic approvals and explicit denials default to empty collections. Denial takes precedence. Calls the effective policy permits may run unattended. Deny any call that would need a human, fail the execution if denied work prevents completion, and reject an unenforceable required scope before native work begins. | Tool exposure, prompt suppression and access boundaries solve different problems. An approval list alone cannot confine reads. The provider enforces supported settings. Keep D17: no general contradiction engine for workflow authors. |
| D61 · IDs, results and immutable data | IDs for text units and tool calls are local to one execution. Keep missing tool IDs absent. Completed results require `error=None`. Other statuses can carry available error details. Final text, including reliable partial text on an incomplete run, is optional. Preserve D42 result identity. Freeze nested JSON into a read-only mapping over copied data and tuples, accepting JSON scalars, string-keyed objects and arrays. Reject cycles, non-finite numbers and unsupported objects. Convert back to fresh JSON-compatible containers with one helper. | Shared mutable payloads and shallow copies lose historical evidence. Standard-library types avoid another dependency. A completed code review may report defects and still be a completed execution. |
| D62 · Failure and context | Preserve the original exception and traceback. Attach formatted secondary cleanup diagnostics as exception notes. A sole cleanup failure propagates normally. Await each callback in order without an automatic handler timeout. Propagate cancellation, keeping explicit stop/steer controls deferred. Execution settings belong to the invocation. Workflow identity, logging and traces belong to existing integration infrastructure. | Wrapping both failures changes the exception callers catch. Logging alone may lose secondary evidence. Defer configurable handler policies, an empty harness settings class, new context types and hook/control implementation. |

**Recursive permissions.** The accepted scenario is a project-data boundary: an unattended agent may read the tree rooted at `docs/` and edit only the subtree rooted at `docs/drafts/`. A working directory locates files. A pre-approved edit grants an action. A filesystem restriction must actually cover all enabled routes to project files. An unfulfillable request is rejected explicitly. Native runtime-support files may have provider-specific exceptions which must be documented and assessed against the requested restriction. No model choices, tool spellings or Claude permission patterns are universal SDK identifiers.

**Open schema and compatibility work.** The illustrated bare-name tuples cannot encode recursive access. Candidate: add optional typed read/write project roots inside `PermissionSettings`, with relative paths anchored to the invocation directory and recursive scope. Settle omitted vs empty roots, exact read/edit/write meaning (including create/delete), and whether a scoped approval references a path or a granted operation. At this December 1 checkpoint, cross-adapter tool identifiers were open. D63 subsequently selected Playbook string IDs. Claude's `Read` / `Edit` are native example names. Do not introduce a universal tool catalog by implication. The model selection obligation is accepted, its ABC signature remains open. Exact ID string constraints, JSON constructor container types and conversion API, diagnostic detail and C01/Q12 remain to be finalized. The stage/milestone boundaries stand.

The [provider comparison and planned acceptance](research/README.md#unattended-filesystem-scenario) records the independent review. M1 verifies representability, M2 exercises deterministic mapping, and Stage 05 must prove native behavior for each supported integration. The [M1 milestone record](m1-contracts-models/README.md#milestone-status) pins the approved design, tests and plan.

## Current M1 decision reconciliation — 2026-11-26

Historical checkpoint. For subsequent resolutions, see [D58–D62](#m1-invocation-settings-and-permissions).

D57 — **Authorized documentation consolidation:** Sharon requests carrying all earlier agreed design choices into the M1 design PR so work can continue with the same history available. He also suggests continuing detailed design in this conversation. Record the existing approvals and their reasons, distinguish unresolved details, and preserve the newer M1 decisions D54–D56. This authorizes documentation maintenance within the current boundary; it does not approve an unresolved schema, complete M1 design, implementation, guarded architecture amendment or merge. D05 remains the existing minimal-reuse decision.

**Readiness correction:** M1 is ready to continue detailed design. It is not ready for implementation. The seven-item remaining-work list combines already-approved foundations, genuine open details and design-package preparation. Earlier broad “open” summaries must not be used to reopen an answered choice. The originating conversation's earlier implementation-readiness claim was premature.

**Sources and placement:** this reconciliation reviews the conversation, full active specification/board, milestone plan and current M1 package. PR #72 at `1097d8869515247b1f7f16e92d4136f59c84d382` contains D54–D56; its base is PR #45 at `b9d912fa5a8e984885d1808147cdb10297575ed5`. Main remains `d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7`. Changes stay on #72's branch under Stage 04; #45 remains open and merges last. This is a continuation aid within the shared decision board, not a second decision authority.

### Approved foundations to carry forward

| Topic | Approved choice and reason | Authority / alternatives retained |
|---|---|---|
| Product and replacement | Small robust MVP; application-owned types and replaceable execution. Eventual coder/reviewer workflow grounds requirements; future service extraction remains possible. | D02–D06/D11/D50/D51. No whole-framework/UI adoption, provider parity guarantee or service transport now. |
| Ownership and wiring | Roles own task interpretation/handling; assembly selects and injects an adapter through the harness. Native runtime keeps its model/tool loop; CrewAI keeps scheduling. | D03/D04/D22 and inherited B02/B03. Provider construction inside role logic and provider switching inside harness.run were not chosen. Exact constructors, selection scope and lifetime remain open. |
| Behavioral interfaces | Separate Agent, ExecutionAdapter and generic EventMapper ABCs, with required async handle_event, async run and synchronous map respectively. Mapper returns zero/one/many events in a list. EventHandler is Callable[[AgentEvent], Awaitable[None]]. | D09/D15/D21/D23–D26. One-method modules are intentional. No fourth handler ABC, SettingsAdapter hierarchy or extra methods for symmetry. Ordinary ABC checks, static typing and behavioral tests have distinct roles. |
| Role handling | Each concrete role explicitly implements handle_event; no-op permitted. A handler can inspect the union using match/case. | D24–D26/D37/D42. Per-event mandatory methods and event behavior ABCs were not selected. Provider adapters never implement role-specific handling. |
| Event/result schema | Five variants and D36 fields/status vocabularies are approved; frozen event/result dataclasses, status enums and AgentEvent union. TextProduced is a completed text unit, not necessarily the end of execution. | D34/D36/D37. Retain tool_call_id, text_id and output. ExecutionResult has completed/failed/cancelled/indeterminate, final_text and error. Extra usage/deltas/reasoning/progress remain future choices. |
| Missing evidence | Missing tool_call_id and unknown tool status are distinct. Never infer pairing from tool name, proximity or an invented identifier. | D36/D38. A reliable alternate native key can be normalized; provider-specific unsupported evidence handling remains later design. |
| Lifecycle and delivery | Harness owns local start/finish; start precedes adapter invocation; normal returned result is the same object carried by finish and returned to caller. Await callbacks sequentially per execution, preserving mapper order. | D42/D49. No global ordering, detached callback queue or guarantee that waiting pauses a native runtime. |
| Failures and cleanup | Stop processing and propagate handler/unexpected adapter exceptions. Failed start prevents adapter invocation. Skip finish after either exception; never retry a failed finish handler. Cleanup is independent. Original failure/traceback remains primary; retain secondary cleanup diagnostics; sole cleanup failure propagates. | D43/D45–D48. No blanket exception-to-result conversion, fabricated terminal result or hidden cleanup failure. Returned unsuccessful runtime outcomes still use normal finish delivery. D44 configurable/injected error policy remains deferred. |
| Permissions/settings | Autonomous execution or clear failure; no human wait. Distinguish available tools, automatic approval and denial. Adapter translates supported controls; native runtime/sandbox enforces them. Settings conversion begins as a provider-local function. | D16–D18/D21, Q23 and inherited capability rules. No custom contradiction/security engine. Unsupported requirements must not be silently weakened; exact fields/defaults and failure representation remain open. |
| Validation | Validate agreed, locally decidable schema constraints at construction, including nested values and agreed cross-field rules; propagate errors without substitute objects or silent coercion. Wrong type raises TypeError; invalid correctly typed value raises ValueError; diagnostics identify model, field and rule. | D54/D55. Boundary-only validation and a custom validation exception were considered and not selected. No filesystem/provider capability proof at construction. |
| Immutability and extension | Events are deep immutable snapshots: producer aliases and consumer operations cannot mutate nested content. Future schemas may add fields/new instances. | D37/D56. Mutable payloads and copying alone were not selected. Future hook responses may carry additional context, but current EventHandler still returns None; BC04 remains Pending. |
| Delivery boundaries | M1 contracts/data; M2 harness/fake adapter and fake mapper; M3 standalone DemoAgent; M4 maintained CrewAI integration; Stage 05 real providers/roles. M1–M3 need no context/telemetry. | D27–D30/D39–D41/BC03. Fake must exercise mapping, but cannot prove native enforcement. No placeholder context, new logger or scope expansion. |

### Seven-item remaining-work list, reconciled

These are residual tasks, not seven entirely undecided topics. The M1 design owner prepares concrete proposals and traceability; Sharon resolves meaningful new behavior or changes to agreements.

| Item | Settled foundation | Exact remaining work / owner |
|---|---|---|
| 1. Request data | Task/instructions plus execution configuration boundary; D54/D55 construction validation and error rules. | M1: choose precise request fields, required/optional/default rules and value constraints. No exact request schema is approved yet. |
| 2. Settings/permissions | D16–D18/D21 and Q23 fix unattended behavior, category distinctions, native enforcement and simple translation. | M1: select initial supported fields/defaults, representation and unsupported-policy outcome. Do not assume allowed_tools means exclusive availability. Native denial-to-outcome mapping and actual enforcement evidence belong to Stage 05. |
| 3. Identity/results | D36–D38 fix field names, types/status vocabularies, no guessing; D42 fixes normal terminal/result identity. | M1: exact local-ID scope/constraints and valid combinations of result status/final_text/error. A cancelled enum value alone does not approve a cancel API. Extra envelope/context fields are not implicitly required. |
| 4. Immutable representation | D37/D56 settle frozen dataclasses and deeply immutable event snapshots; D54/D55 settle validation behavior. | M1: propose exact immutable containers, accepted JSON/container inputs, copying/freezing and JSON-compatible conversion. Decide remaining model representations explicitly. Do not ask again whether events should be immutable. |
| 5. Failure details | D43–D49 settle propagation, terminal suppression, cleanup precedence and sequential callbacks. | M1: select concrete secondary-cleanup diagnostic representation where needed by the contract; determine and explicitly record which slow-handler/cancellation details are required before lock versus deferred. M2 owns harness verification. New stop/hook/control APIs still require scope approval. |
| 6. Architecture/structure | D03/D09/D14/D21–D26/D42 fix intended role/execution ownership and separated contracts. | M1: present exact C01/Q12 logical amendments to architecture.md and project-structure.md, including dependency rules, before editing guarded meaning. Reconciliation remains open; it does not justify redesigning the approved ownership. |
| 7. Approval package | Incremental design approval and D32/BC03 boundaries already apply. | Design owner: complete design/test/plan, exact paths/checks and requirements → decisions → behavior → tests → implementation mapping; present remaining blockers and one concrete candidate SHA for Sharon's approval. No approved whole-package SHA exists. |

Existing test-design anchors: D24–D26 → M1-T01/T02; D34/D36–D38 → M1-T03/T04; D54/D55 → M1-T05/T08/T09; D56 → M1-T10/T11. M1-T06 awaits the concrete permission subset; M1-T07 awaits the guarded dependency reconciliation. D42–D49 are M1 contract obligations with executable harness/mapper/failure evidence assigned to M2. These are planned cases, not passed tests or a completed traceability matrix.

### Continuation and deferred work

Continue M1 here or from [the design handover](m1-contracts-models/design-agent-handover.md), against the same records. Suggested next discussion: the smallest concrete ExecutionRequest, followed by settings/permissions; bring two or three options only for the unresolved behavior, with a recommendation and tradeoffs. This ordering is a working recommendation, not a new approved schema.

Retain hooks/BC04, cancellation controls, future configurable error handling, service extraction, richer events and eventual execution logging as explicitly pending/deferred requirements. Do not turn them into current acceptance merely to keep extension possible. Native SDK choice, versions, licensing/reuse and parity checks remain Stage 05. Research is historical documentation/source evidence; this update performs no fresh upstream validation or library adoption.

When editing any agreement, first surface the conflict and follow D07/D32. Preserve each original decision, alternative and approval record. Current summaries below point to later resolutions; dated revision sections remain history. No active M1 implementation handoff or frozen approved package was found; no code, test acceptance, prerequisite or milestone boundary changes are made by this consolidation.

### Consolidation checks and impact

Checked the eight-file documentation change against parent `1097d8869515247b1f7f16e92d4136f59c84d382`: stage-local scope, Markdown link targets/available anchors, balanced fences, whitespace and unchanged original D42–D49/D54–D56 sections. The first link-check pass treated an inline Python generic as a Markdown link; excluding inline code corrected that checker false positive without altering the source example.

The existing M1-T01–T11 acceptance document is unchanged; no acceptance requirement was added or removed. Milestone boundaries and guarded architecture/structure/governance are unchanged. Public guides have no impact because supported application behavior is unchanged. Atlas navigation, catalogue status and generated views are unchanged; no rebuild or freshness run is claimed for this update, and Sharon retains HTML regeneration ownership under D53. No runtime, application tests, native checks or implementation acceptance are claimed.

## How to read this board

Statuses: **Approved**, **Inherited baseline**, **Proposed**, **Open**, **Answered**, **Deferred**, **Superseded**, **Done**. A researched option is not an approved decision. “Not selected” does not mean permanently rejected.

Evidence levels:
- **Direct**: Sharon's visible instruction or approval in this conversation.
- **Repository**: an approved canonical design, not a new approval inferred from a suggestion.
- **Handover/exploration**: historical reconstruction or explicitly exploratory notes.
- **Research**: observed source behavior; no adoption decision.

This board is comprehensive for the recoverable decisions relevant to this design discussion; it is not a claim that an inaccessible original transcript has been read in full. Unknown historical reasons remain unknown.

**Previous checkpoint, revision 13 (updated by D33/D34 below):** D26's three ABCs remain accepted. D27–D32 below record the parallel planning boundary, deterministic delivery direction and authorization for this documentation PR with plan-first scope control. [specifications.md](specifications.md) is the current working specification; [milestone-plan.md](milestone-plan.md) owns proposed delivery boundaries. Discussion approvals do not silently promote a locked canonical stage baseline. Earlier proposals and revision sections retain their historical status.

## Approved decisions in this discussion

| ID | Decision and status | Alternatives and rationale | Evidence / consequences |
|---|---|---|---|
| D01 | **Approved** — Maintain these two records on every substantive iteration. | Conversation-only memory was insufficient to prevent drift. Separate current specification from decision history. | Direct, 2026-11-14. Record decisions, questions, answers, reasons and alternatives. [Revision 56](#maintenance-rule) scopes the two-record updates to stage-level changes. |
| D02 | **Approved** — Small isolated execution integration with an application-owned boundary. | Direct provider coupling and dependence on an entire external framework make replacement harder. Prefer a replaceable provider/library behind our contract. | Direct. Replacement means compatible behavior, not automatic feature parity. |
| D03 | **Approved, amended by D09** — Separate role packages under `agents/` from adapters under `execution/`; the original single `contracts.py` part is superseded. | Mixing reviewer behavior with SDK mechanics obscures ownership and replacement. Earlier more expansive folder candidates remain exploratory. | Direct: “I like it… Mark that as… desired file structure.” Desired layout, no implementation yet. |
| D04 | **Approved direction** — Provider adapters translate into our typed events and call a role-supplied handler. | Historical `CoderMessages.handle(ClaudeSDKMessage)` leaked native types. Merely wrapping a native stream did not solve role coupling. | Direct request plus handover correction. Class/method choices are subsequently accepted under D25/D26; event schema and scheduling/failure details remain Q01/Q02/Q10. |
| D05 | **Approved** — Research the existing projects and take only the useful minimum. | Wholesale framework/UI adoption is not justified by the translation need. Building every feature ourselves is also not the goal. | Direct. No package or copied implementation selected. |
| D06 | **Approved** — Start relatively simple; examine events first and define settings/permissions/hooks deliberately. | A complete harness abstraction with many concern-specific adapters would introduce decisions before requirements. | Direct. No approval yet for a settings-adapter/permission-adapter/hook-adapter hierarchy. |
| D07 | **Approved** — Check contradictions and notify Sharon before changing an agreed decision. | Silent overwrites lose reasoning and can conflict with other components. | Direct. Retain superseded decisions and link their replacements after approval. |
| D08 | **Approved historical scope; PR restriction amended by D31** — Documentation and research now; runtime implementation remains unrequested. | Earlier instruction was “Do not implement anything yet”; this turn authorizes records and research. | Direct. At that checkpoint no code, dependencies, PRs or provider runs. D31 later permits this draft documentation PR only. |
| D09 | **Approved** — Put each behavioral interface in a separate file; replace the single `contracts.py` arrangement. | A single file was the previous arrangement. Sharon explicitly prefers separately visible interfaces, consistent with his Java experience. Separate modules do not require separate packages or services. | Direct, 2026-11-14. Earlier arrangement preserved in D03/H13; exact expanded filenames proposed in P07. |
| D10 | **Approved requirement** — Adapters and event mappers have explicit abstract contracts with required methods. | Earlier P02 suggested structural Protocol. Sharon wants missing required implementations to be caught, so nominal ABC contracts are the current implementation recommendation. | Direct. Initial signatures were open; D26 subsequently accepts the minimal declarations. Mandatory contracts do not guarantee correct behavior by themselves. |
| D11 | **Approved** — Build a robust, extensible MVP with only the basic feature set initially. | Sharon explicitly corrected his earlier “POC” wording; it must not imply quick/disposable implementation. | Direct correction takes precedence. Keep interfaces, typed data, failure semantics and meaningful checks. |
| D12 | **Approved requirement** — Support basic agents, settings, permissions and execution-event logging. | Output-only observation is insufficient for the intended product. Exact fields, policies and logging coverage are not yet selected. | Direct. Coder read/edit and reviewer read were a proposed first scenario, not a complete role or security specification. |
| D13 | **Approved delivery boundary** — Deliver the shared execution foundation; exclude actual provider adapter implementations. | Full native SDK integrations are a later integration deliverable. | Direct. Does not authorize runtime implementation in this design turn. The fake's inclusion is subsequently accepted under D14/D20; Q20 is subsequently answered by D29: native mappers are deferred too. |
| D14 | **Approved desired structure** — Accept the expanded tree shown in the previous response: contracts directory with separate adapter/mapper/callback modules, shared models/settings/permissions, common harness, fake implementation and later native provider directories. | Continues D09–D13. Keeps the foundation explicit and extensible without introducing a separate adapter object for each concern. | Direct: Sharon says he likes the detailed example and agrees with the pushbacks. Approval covers the displayed structure/responsibilities, not every unshown detail in P07 or an instruction to implement. |
| D15 | **Approved** — Use the ABC approach for mandatory adapter/mapper methods; keep adding events distinct from adding required methods. | Sharon clarifies he meant adding a new required method, not adding an enum/event variant. This resolves the earlier misunderstanding. | Direct. Regular ABC inheritance prevents instantiating incomplete subclasses; typed signature checks and semantic tests remain necessary. |

## Inherited approved baseline

| ID | Existing decision | Alternatives / known reason | Source |
|---|---|---|---|
| B01 | Modular Python application with narrow external integration boundaries. | One project/package is sufficient now; multi-package or global domain/application/infrastructure reorganization was deferred in the handover. | Approved architecture/structure; handover for historical alternatives. |
| B02 | CrewAI Flows owns workflow steps/routing/state. | An adapter or tracing UI must not silently become the scheduler. | Approved architecture. |
| B03 | Workflow-facing requests/results are provider-independent; native types stay inside adapters. | Capability differences remain explicit rather than presumed interchangeable. | Approved architecture. |
| B04 | Langfuse is the initial tracing integration; observability does not own workflow truth. | Other logging/storage/export choices are separate work, not decided by this execution design. | Approved architecture. |
| B05 | External runtime YAML and separate secrets; `app/application.yaml` is shared configuration. | A separate `configs/` directory for a single file was not needed in the historical refactor. | Approved structure; handover for rationale. |
| B06 | Deterministic executors and offline workflow checks; live integration checks explicit. | Do not make ordinary regression checks depend on live paid models. | Approved architecture. |
| B07 | Workflow ABC validates lifecycle/input/output; registry resolves configured classes. | This existing workflow decision does not settle the execution Protocol/ABC question. | Workflow-contract design and approved architecture. |
| B08 | Atlas distinguishes Current and Explorations and is a projection of source documents. | A visual depiction is not independent approval of a proposed class or folder. | Approved architecture. |
| B09 | Release building, release discovery/launch and application execution have distinct responsibilities. | Earlier runtime refactor split these responsibilities; no new restructuring is requested here. | Approved structure and historical handover. |

No current PR/merge status is inferred from stale handover prose. The decision records preserve design reasoning, not a duplicated project progress database.

## Historical alternatives and objections retained

| ID | Option | Status and reason |
|---|---|---|
| H01 | Role handler accepts native Claude/Codex messages. | **Superseded direction** by D04: ties role logic to SDKs and defeats replacing the adapter. |
| H02 | Adapter merely wraps the native loop and forwards native messages unchanged. | **Not sufficient** for D02/D04; translation at the owned boundary is necessary. |
| H03 | `Executor.start(request) -> ExecutionHandle` with event iterator/result/close. | **Exploratory alternative** to injected callback, not a rejected design. More explicit lifecycle but more API surface; Q02 remains open. |
| H04 | Broad event catalogue including deltas, snapshots, tool lifecycle, usage, sessions and terminal status. | **Exploratory**, no schema approved. Distinguish real provider evidence from derived lifecycle. |
| H05 | Every backend supports the same timing, permissions, sandbox and controls because names match. | **Not an accepted guarantee**; capability and semantic differences must be explicit. |
| H06 | Event observer can veto a tool action. | **Invalid conflation** in the earlier discussion: post-action observation cannot enforce a pre-action decision. Define a real request/response control boundary if needed. |
| H07 | Verifier needs more evidence, therefore expose all native messages. | **Unselected**. First use role-owned structured outputs; add shared evidence where necessary; reject unsupported requirements. Deterministic application verification may provide stronger evidence. |
| H08 | Separate event/settings/permission/hook adapter classes immediately. | **Partly resolved:** event mapper is accepted; D21 selects a settings conversion function, not a SettingsAdapter. Separate permission/hook interfaces remain unselected future suggestions. |
| H09 | Adopt an existing project's entire desktop UI/runtime. | **Not selected**. UI ideas may be useful separately; importing their full architecture is not necessary for event translation. |
| H10 | Build all harness features ourselves. | **Not selected**. D05 explicitly calls for learning from existing implementations and considering reuse. |
| H11 | Put every event field, recovery guarantee and retry policy into the first contract. | **Deferred**, requirements and native capabilities must establish need before adding these guarantees. |
| H12 | Mandatory generic agent base class, role registry, or a full coder/reviewer/verifier catalogue. | **Partly adopted later:** D25/D26 approve the narrow Agent ABC requiring handle_event. A role registry, full role catalogue and broader agent framework remain exploratory, not approved by that decision. |
| H13 | Single `execution/contracts.py` for all behavioral contracts. | **Superseded** by D09. Former approved tree had reviewer files, `execution/contracts.py`, `events.py` and per-provider `adapter.py`/`event_mapper.py`. Role/provider separation remains approved. |
| H14 | Structural Protocol as the primary adapter mechanism (P02). | **Superseded recommendation** by D10/P07's explicit required abstract contracts. The typed callback is subsequently accepted under D25/D26; detailed ordering/failure policies remain open. |
| H15 | Describing this work as a POC. | **Corrected by Sharon** to robust MVP (D11); do not carry the earlier label forward as the product scope. |

## Questions and resolution log

| ID | Question | Status | Answer / next evidence |
|---|---|---|---|
| Q00 | Where do role logic and provider execution belong? | **Answered** | D03; approved desired folder structure in specifications. |
| Q01 | Which events and payloads are necessary first? | **Answered for M1 · D34/D36–D38/D61/D65** | Five event types, fields, execution-local IDs and missing evidence are defined. Each Stage 05 provider supplies its native mapping evidence. |
| Q02 | What execution/callback interface, class mechanism and delivery semantics? | **Answered for M1 · D24–D26/D42–D49/D62/D75** | One keyword-only callback on run, ordered mapper output and the typed tool resolver are fixed. M2 verifies sequential delivery, normal result identity and the specified exception paths. |
| Q03 | Which Codex integration surface and Claude SDK mode/version? | **Open** | SDK versus app-server affects streaming, permissions and controls. |
| Q04 | Which settings are common and which stay provider-specific? | **Answered for M1 · D58–D60/D63–D78** | Four frozen settings groups, their defaults and the three tool collections are pinned. Each adapter prepares model/effort and tool settings inside run. Stage 05 proves native mappings and enforcement. |
| Q05 | Are interactive permissions and user questions needed in the first scope? | **Answered for MVP · D58–D62** | Unattended: deny calls requiring a human. If a denied action prevents completion, report failure. |
| Q06 | Which hooks, cancellation, steering and session controls are required? | **Partly answered · D62** | Cancellation propagates and callbacks have no automatic timeout. Runtime controls, hooks, steering and session reuse remain open or deferred; BC04 is Pending. |
| Q07 | Reuse a dependency, copy permitted components, or write thin native wrappers? | **Open** | Study the five projects and licenses; no adoption yet. |
| Q08 | Mandatory behavioral interfaces, payload models and serialization/versioning needs? | **Answered for M1 · D54–D56/D61/D66** | [The accepted design](m1-contracts-models/design.md#json-payloads-and-export) fixes the modules, helper signature, immutable representation, fresh JSON export and model/field/rule diagnostics. Event wire serialization and versioning are outside M1. |
| Q09 | How do events connect to run/step context and observability? | **Open for integration · C01 resolved** | Execution owns native-to-role mapping. The integration still needs to define correlation and telemetry without adding required workflow context to standalone events. |
| Q10 | What happens on slow/failed handlers, disconnects or partial evidence? | **Answered for MVP · D58–D62** | Sequential awaits without an automatic timeout, cancellation propagation and formatted secondary cleanup notes are settled. Runtime controls are deferred. |
| Q11 | Is a UI needed; which actions may it issue? | **Open / later** | UI references are not a committed UI requirement. |
| Q12 | How should canonical ownership wording be reconciled? | **Answered** | See [RU01/RU02](repository-updates.md#proposed-guarded-amendments-for-c01-and-q12). Role events are independent of telemetry. |
| Q13 | Can these two records replace guarded repository authority silently? | **Answered** | No; D07 and inherited design contract. They record the new working agreement and pending reconciliation. |

When a question is answered, retain its row, add the answer and decision ID, and record any prior rejected or superseded alternatives. Do not delete the question.

Additional research questions resolved in revision 2:

| ID | Question | Status | Answer / source |
|---|---|---|---|
| Q14 | Are events only assistant messages? | **Answered — research** | No: tool/action evidence, usage and lifecycle can also be observed. Initial scope remains Q01. |
| Q15 | Must a Python application add a JavaScript bridge for Codex? | **Answered — research** | No inherent requirement: official Python SDK over app-server exists. Exact controls/version remain Q03/Q05. |
| Q16 | Can AgentDock currently be assumed to grant open-source code reuse? | **Answered — research** | No: its README says no license and rights reserved. No adoption selected. |

New questions from the MVP clarification:

| ID | Question | Status | Answer / next evidence |
|---|---|---|---|
| Q17 | What exactly must the harness log, and through which existing integration? | **Open** | D12 requires logging. Propose normalized execution events/results first; CLI-equivalent raw diagnostics, retention and export-failure policy need scope. |
| Q18 | Is coder read/edit plus reviewer read the initial scenario, and what enforces it? | **Partly answered · D60/D68/D70/D77** | File scopes and preapproval are settled. A permitted write creates or replaces the whole file. D78 defers deletion design and native enforcement evidence to Stage 05. |
| Q19 | Accept the expanded tree and shared harness wrapper? | **Answered · D14/D24–D26/D75** | The role/execution split and common harness are approved. The [M1 package](m1-contracts-models/README.md) fixes shared calls, data and error semantics. M2 demonstrates the executable path. |
| Q20 | Are concrete native event mappers deferred along with real adapters? | **Answered by D29** | Native SDK integration includes its concrete adapter and mapper later; the fake mapper belongs to the foundation. Earlier open status is retained in historical sections/snapshots. |
| Q21 | Does TextProduced mean the end of a turn/execution? | **Answered · D34/D36** | TextProduced describes a completed text unit. Several units may arrive over a run. ExecutionFinished carries the normal result. |
| Q22 | Can Python reject a subclass missing a newly required abstract method? | **Answered — language behavior** | Ordinary ABC subclasses cannot be instantiated until required methods are implemented. Signature compatibility and semantic coverage require static checks/tests; adding an event type is not adding an abstract method. |
| Q23 | Does our adapter implement permission enforcement itself? | **Answered — responsibility clarification** | Configure and validate the provider's supported controls; the SDK/runtime and relevant sandbox enforce them. No duplicate filesystem-security engine is proposed. Exact policy mapping and native acceptance tests remain open. |

## Conflict register

| ID | Conflict / tension | Status | Required handling |
|---|---|---|---|
| C01 | The earlier guarded architecture described execution mapping as exploratory and the structure table omitted application roles. | **Resolved for M1** | Sharon approved execution-owned event mapping and delivery and the sibling `agents/` and `execution/` packages. The amended guarded files record both decisions. Q34 on demo helper layout belongs to M3. |
| C02 | “Minimal” integration versus settings/permissions/hooks/controls requested for investigation. | **Partly resolved** | D11/D12 establish robust MVP with basic settings/permissions/logging; advanced hooks and controls still need scope. |
| C03 | Previous single-contract-file arrangement versus separate mandatory interfaces. | **Resolved** | D09 explicitly authorizes the change. Flagged before updating records; original arrangement retained under D03/H13. |

## Actions

| ID | Action | Status |
|---|---|---|
| A01 | Create the specifications and decision board. | **Done** — revision 1. |
| A02 | Verify reference projects and current native event/control surfaces. | **Done at revision 2** — historical source/doc review below; live parity and selected-version checks remain future work. |
| A03 | Propose minimal typed events, callback and mapper responsibilities. | **Done.** P01–P06 preserve proposals. D24–D26/D34/D36–D38 and the approved M1 package fix the contracts. |
| A04 | Obtain Sharon’s choice on the initial contract. | **Done.** The [M1 package](m1-contracts-models/README.md#milestone-status) records the approved revision and subsequent acceptance. |
| A05 | Reconcile the affected canonical architecture. | **Done for M1.** [RU01/RU02](repository-updates.md#proposed-guarded-amendments-for-c01-and-q12) record execution ownership and placement. |
| A06 | Maintain the two active specification/decision records on each substantive iteration. | **Ongoing for stage-level changes.** D31 places the active records in this package. The [maintenance rule](#maintenance-rule) assigns local entries to their milestone board. Original revision-12 files remain frozen snapshots. |
| A07 | Review the complete working records for discrepancies and design readiness. | **Done for revision 12** — findings F01–F09 below; no runtime tests or implementation. |

## Reference register

| ID | Source | Why study it | Adoption |
|---|---|---|---|
| R01 | [Vercel AI SDK harnesses](https://github.com/vercel/ai/tree/main/content/docs/03-ai-sdk-harnesses) | Common application-facing streams over agent runtimes. | None |
| R02 | [Triad Labs Harness SDK](https://github.com/Triad-Labs-Inc/harness-sdk) | Adapters, capabilities, reverse permission/input paths and shared tests. | None |
| R03 | [UnifiedAgentWrapper](https://github.com/PentestGPT-Project/UnifedAgentWrapper) | Python request/event/result mapping. | None |
| R04 | [InHarness agent-adapters](https://github.com/inharness/agent-adapters) | Unified iterable events and explicit provider differences. | None |
| R05 | [AgentDock](https://github.com/crossainthero-lab/AgentDock) | Adapter ownership and a separate UI consumer. Licensing must be checked before reuse. | None |
| R06 | [Claude Agent SDK Python](https://github.com/anthropics/claude-agent-sdk-python) | Authoritative native message, option, permission and hook types. | Integration under investigation |
| R07 | [Codex source](https://github.com/openai/codex) / [app-server](https://developers.openai.com/codex/app-server) | Authoritative SDK and protocol differences. | Integration under investigation |


## Research findings — 2026-11-14

**Evidence, not approval.** Relevant documentation and source types/mappers were inspected. No project was installed or run, no feature-parity test was performed, and no version has been selected for Agent Playbook. Upstream default-branch source and published SDK releases can differ. Pin and verify a concrete SDK/runtime pair before implementation.

### What to learn from the five projects

| Reference | Verified useful pattern | What to take as a design reference | What not to adopt automatically |
|---|---|---|---|
| R01 — Vercel | A harness abstraction separate from ordinary model providers; runtime output projects into compatible application streams. Its harness packages are explicitly experimental. | Preserve the native runtime and own a stable consumer boundary. | The entire TypeScript framework, sandbox/session stack, or an assumption that its experimental harness API is stable. |
| R02 — Triad | Actual `ProviderAdapterV1`/`ProviderRuntime` types separate event output from permission/input responses; capabilities and shared adapter contract tests are explicit. | A narrow behavior contract, truthful capabilities, reverse translation for decisions, and a shared fixture suite. | SQLite history, persistent session management, queues, replay and its full public event catalogue before our requirements justify them. |
| R03 — UnifiedAgentWrapper | Python frozen dataclass event union; separate Claude/Codex normalization; current Codex backend uses the official Python SDK over app-server. | Python organization and concrete message-to-event mapping examples. | Its raw-event escape hatch in role logic, zero defaults for missing usage, or treating its similarly named sandbox policies as equivalent enforcement. README describes no interactive permission prompts or mid-turn controls. License/reuse terms remain to verify before copying/adoption. |
| R04 — InHarness | Typed `AsyncIterable<UnifiedEvent>`; capability differences documented. Its Codex TypeScript SDK path describes synthesized full-text “deltas” and a fixed approval policy. | Explicit capability descriptions and distinguishing native timing from synthesized output. | Treating its Codex limitations as limitations of app-server; silently dropping required settings; importing its whole catalogue. |
| R05 — AgentDock | Adapter owns launch, event translation, interaction-response mechanics and stop/resume semantics; UI consumes common types. | Clear ownership and UI separation. | The Electron application, Pro orchestration, or assuming its chosen Codex transport defines all Codex capabilities. Its README currently says there is no license and rights are reserved: use as a design reference; code reuse is not selected. |

The Python wrapper is the closest structural example, and Triad provides the strongest reference for bidirectional controls. Vercel confirms the larger pattern. These are research conclusions, not production-quality or adoption endorsements.

### Native surfaces: what can be translated

| Information | Claude Agent SDK Python | Codex app-server / Python SDK | Initial proposal |
|---|---|---|---|
| Completed assistant text | `AssistantMessage` with `TextBlock`; current docs describe completed blocks, potentially several under one message ID. | `item/completed` for an `agentMessage`. | `TextProduced`, keyed by a locally normalized text-unit ID. |
| Incremental text | `StreamEvent` carrying `content_block_delta/text_delta` when partial messages are enabled. | `item/agentMessage/delta`. | Optional `TextDelta` later; do not double-append the final completed text. |
| Observed tool/action call | `ToolUseBlock` gives call ID/name/input. | Relevant `item/started` or completed item evidence for commands, MCP tools and file changes. | `ToolCallObserved`; explicitly not proof of approval or actual execution start. |
| Observed result | `ToolResultBlock` associates output/error evidence with a tool-use ID. | Relevant `item/completed`; command exit/output, MCP result/error, file-change status. | `ToolResultObserved`; preserve unknown status and typed evidence where available. |
| Terminal outcome | `ResultMessage` subtype, error flag, terminal reason and result; transport exceptions are separate. | `turn/completed` with its status; transport failures remain separate. | `ExecutionFinished`; “completed event received” alone does not mean success. |
| Usage | Result usage, optional cost and model usage. | Token-usage notifications / collected turn result. | Put optional scoped usage in the final result first. Missing is not zero; thread totals are not per-execution increments. |
| Reported reasoning | Thinking blocks or supported partial updates. | Reasoning items/summary updates. | Later, only what the runtime exposes; do not promise all internal reasoning or equal timing. |
| Command output / changed files | Tool-specific result evidence; arbitrary text is not a reliable command/file schema. | Structured command/file items and supported output updates. | Later typed evidence if a verifier actually needs it; no fabricated parity. |
| Session identity / compaction / subagent activity | Init/system/task messages and supported hooks, varying by version and SDK. | Thread/item/other protocol notifications, varying by version and surface. | Capability-specific later extensions, not required for the first five events. |
| Permissions / user questions | `can_use_tool` and supported hooks; callbacks return provider-specific decisions. | Server-initiated approval/input requests with matching responses. | Separate control contracts if needed; not just one-way events. |

The official Codex Python SDK now controls app-server, exposes typed notifications via a turn handle's `stream()`, and documents steer/interrupt methods. This is a viable candidate for the Python application without a TypeScript bridge. The reviewed high-level Python documentation did not establish a complete application-owned interactive approval response bridge; verify that exact requirement against the selected SDK/version or use a direct app-server control adapter. **Protocol capability does not prove every SDK exposes it.**

Keep the other Codex surface separate: TypeScript `@openai/codex-sdk` has `thread.started`, `turn.started/completed/failed`, `item.started/updated/completed` and `error` events with typed items. Its event schema is not the app-server notification schema. InHarness's synthesized text behavior is specific to its selected integration.

Claude's current Python type definitions include hooks such as PreToolUse, PostToolUse, PostToolUseFailure, UserPromptSubmit, Stop, SubagentStart/Stop, PreCompact, Notification and PermissionRequest. Hook availability differs even between Claude's Python and TypeScript SDKs. An observer receiving our `ToolCallObserved` is not a substitute for an enforceable pre-tool hook.

### Source snapshot

These are **blob SHAs of the inspected files**, not repository commits or pinned dependency releases. Links point to upstream default branches and may change.

| Source | Inspected path | Blob SHA |
|---|---|---|
| Vercel | [Harness overview](https://github.com/vercel/ai/blob/main/content/docs/03-ai-sdk-harnesses/01-overview.mdx) | f4b6cf1db6487f4c1a847dfc8ee2b0d610c271ef |
| Triad | [Provider interface](https://github.com/Triad-Labs-Inc/harness-sdk/blob/main/packages/core/src/provider.ts) | c9a622ceae96e03410c5f7bae7c1cadb0afab4d8 |
| Triad | [Shared types](https://github.com/Triad-Labs-Inc/harness-sdk/blob/main/packages/core/src/types.ts) | 2d9c8ce64ac86460cfa73dc6468534a6700fd54d |
| Triad | [Adapter design](https://github.com/Triad-Labs-Inc/harness-sdk/blob/main/docs/provider-adapters.md) | aa418ece1fe63a585958fde0be851dbc839c3edb |
| Python wrapper | [Events](https://github.com/PentestGPT-Project/UnifedAgentWrapper/blob/main/unified_agent/events.py) | 4ddc3154f6d4484e9623924d6b1a5f7964478550 |
| Python wrapper | [Codex mapper](https://github.com/PentestGPT-Project/UnifedAgentWrapper/blob/main/unified_agent/backends/codex.py) | 9c38b5a4680dda63025711269af87a2b15c4fb45 |
| Python wrapper | [Claude mapper](https://github.com/PentestGPT-Project/UnifedAgentWrapper/blob/main/unified_agent/backends/claude_code.py) | 88c9bec956f3a1c6e93d0420568b27f451a9e8b8 |
| InHarness | [README/event and capability tables](https://github.com/inharness/agent-adapters/blob/main/README.md) | c8b08a96a85768f534c46f203902ea03d43f7498 |
| AgentDock | [README/license statement](https://github.com/crossainthero-lab/AgentDock/blob/main/README.md) | 8b130ba5afa0bbf035e2ac6c0da401a321adc1b4 |
| Claude | [Python message/options/hook types](https://github.com/anthropics/claude-agent-sdk-python/blob/main/src/claude_agent_sdk/types.py) | 5a8358e95141f717f86be2012c49597f7cad54d4 |
| Codex | [TypeScript events](https://github.com/openai/codex/blob/main/sdk/typescript/src/events.ts) | f6ad902779bee05ab0fb9b9cc6a2bca59d52c136 |
| Codex | [Python API reference](https://github.com/openai/codex/blob/main/sdk/python/docs/api-reference.md) | 09031318a4fabfff98529ee9c7057e059742314b |

Additional official documentation checked: [Codex SDK](https://developers.openai.com/codex/sdk), [app-server](https://developers.openai.com/codex/app-server), [Claude streaming](https://code.claude.com/docs/en/agent-sdk/streaming-output), [Claude permissions](https://code.claude.com/docs/en/agent-sdk/permissions), [Claude hooks](https://code.claude.com/docs/en/agent-sdk/hooks), [AgentDock adapters](https://docs.agdc.dev/developer/agent-adapters).

Caution from source comparison: Claude's streaming prose and current Python types differ on some metadata fields, and Triad's adapter design still includes forward-looking declaration wording while source declarations exist. Use selected version source and fixtures to settle exact field availability; do not merge inconsistent snapshots into an imagined API.

## Design proposals and acceptance status

P01–P07 retain their historical proposals and explicit acceptance status. D14/D15 now approve the displayed P07 tree, module responsibilities and ABC approach. Other event/control details remain proposals. P02's Protocol recommendation and the single-contract-file arrangement are historical.

### P01 — Five initial event types (Q01)

**Revision 14 amendment:** D34 accepts the five names and basic meanings only. The table's payload/status details and rules below retain their proposal status unless separately approved; do not interpret catalogue acceptance as wholesale P01 approval.

| Proposed class | Meaning / minimal payload | Reason |
|---|---|---|
| `ExecutionStarted` | Local execution ID and observation time. Emitted once after request validation, before starting provider work. | Common lifecycle marker; it describes the local invocation, not native session readiness. |
| `TextProduced` | Normalized text-unit ID and completed text. | Useful across providers without imposing token streaming on the first version. |
| `ToolCallObserved` | Call ID, action kind/name and available structured input. | Distinguishes observing an intended/represented action from proving it ran. |
| `ToolResultObserved` | Matching call ID, available output and explicit outcome evidence; status may be unknown. | Allows reviewer/verifier logic without importing provider types. |
| `ExecutionFinished` | One `ExecutionResult`: completed/failed/cancelled/indeterminate, final output, optional scoped usage, structured output and error details. | One terminal representation rather than separate overlapping success/error events. |

Proposed common fields: `execution_id`, a sequence number within that invocation and `observed_at`. Exact run/step context integration remains Q09; do not build a second context system. Source-native IDs may be retained internally; application IDs must not be assumed to be native session IDs.

Proposed rules:
- One execution means one bounded task submission through its native internal tool loop. Multi-turn interactive sessions are separate future scope.
- Map zero, one or multiple shared events from one native message. Keep mapping state local to an execution when needed for IDs, complete blocks or result correlation.
- Tool evidence may arrive only when an action completes. Emit call-observed then result-observed if sufficient evidence exists; do not backdate a start time or invent missing input.
- Preserve “unknown” when the native record lacks a success flag, exit code, usage or cost. A textual “tests passed” is not deterministic verification.
- Map shell/MCP/file activities to a small shared action-kind field if required by scope. Provider tool names may be descriptive values, but shared behavior must not depend on native SDK classes or an untyped raw event.
- Complete text units and deltas have different semantics. If deltas are added, give them IDs and distinguish append from completed-snapshot replacement.
- Successful normal delivery has one terminal event and one returned result with identical content. A callback that has failed cannot be promised delivery of a terminal event; expose that failure to the caller (P02).
- Unexpected stream loss is indeterminate unless there is stronger terminal evidence. A cancel request is not proof that side effects stopped. Do not automatically replay an accepted task.
- Do not add an event bus, durable event store, replay protocol or schema migration framework for this initial in-process contract.

Candidate later extensions: `TextDelta`, `ToolProgress`, `UsageUpdated`, typed command/file evidence, diagnostic notices, reported reasoning, compaction and subagent activity. Add only for a concrete consumer need. Final usage can live in the result initially.

Alternative considered: start with all events from one reference library. Not recommended because that imports UI/session/monitoring assumptions and weakens D06. Alternative: use only final results. Simpler, but does not satisfy Sharon's requested event-handling boundary.

### P02 — Historical Protocol proposal and callback rationale (Q02, Q08, Q10)

**Revision 3 status:** the Protocol recommendation is superseded by Sharon's requirement for explicit mandatory abstract contracts (D10/P07). The original rationale below is retained as history. The callback shape is subsequently accepted under D25/D26; callback order, result handling and failure policy still need decisions.

Use a Python `Protocol` for behavior and small frozen dataclasses for event payloads. This uses the standard library and does not force an inheritance hierarchy. Existing project validation models could be reused if runtime validation/serialization is needed; choosing Pydantic is a separate payload-model decision, not the opposite of choosing Protocol.

Illustrative signature only, not implemented code:

```python
EventHandler = Callable[[AgentEvent], Awaitable[None]]

class ExecutionAdapter(Protocol):
    async def run(
        self,
        request: ExecutionRequest,
        *,
        on_event: EventHandler,
    ) -> ExecutionResult: ...

async def handle_event(event: AgentEvent) -> None:
    # Dispatch by our concrete event type.
    ...

result = await adapter.run(request, on_event=handle_event)
```

`AgentEvent` is a union of the five typed event classes. Each concrete adapter satisfies the same contract. The adapter translates native data, then calls the injected callback; it does not require modifying the provider's internal loop.

Default proposal: await callbacks sequentially for one invocation, preserving order and bounded delivery without a background queue. Slow handlers therefore slow observation; handlers should remain short. On a handler exception, surface an explicit delivery failure and attempt provider cleanup/cancellation rather than silently swallowing it. Cancellation effectiveness and any uncertain side effects must be reported. Exact timeout/cancellation behavior remains to settle before implementation.

Use one final result model for both `ExecutionFinished` and the return value. A role's structured reviewer verdict remains its own model, validated by role/workflow logic; transport completion does not validate that verdict.

Alternatives:
- **ABC (original evaluation, corrected in revision 3):** shared default behavior is one reason to use an ABC, but not a prerequisite. Enforcing mandatory methods on ordinary subclasses is also a valid reason, and matches D10.
- **Async iterator:** clean consumer-controlled alternative; an application wrapper can call the same handler. Keep it available if callback delivery becomes awkward.
- **ExecutionHandle:** useful for explicit steer/interrupt/session controls; defer until those capabilities are required.
- **Handler class with one method per event:** more interface churn each time an event is added. One typed entry point is enough initially; internal type dispatch remains possible.

### P03 — Keep settings, control requests and observations distinct (Q04–Q06)

**Revision 5:** D16 excludes human permission/input interaction from the MVP. The corresponding callback rows below describe future extensions.

| Concern | Suggested contract | Provider responsibility | Status |
|---|---|---|---|
| Task input | `ExecutionRequest`: task/instructions and required output contract. | Translate to provider prompt/instruction/output-schema fields. | Proposed |
| Launch/settings | `ExecutionSettings`: only genuinely shared settings such as working directory, timeout and selected model; exact fields still open. | Validate supported settings and translate explicitly; keep provider-only configuration at assembly/adapter boundary. | Proposed |
| Observations | Awaited callback accepting AgentEvent and returning no value. | Map evidence into our events. | Callback shape accepted under D25/D26; failure semantics open |
| Permission decision | `on_permission(PermissionRequest) -> PermissionDecision`. | Map native request into ours; translate the answer back before proceeding. | Optional, unapproved first-version scope |
| User question | `on_input(InputRequest) -> InputResponse`. | Preserve question/request IDs and pending native response correlation. | Optional, unapproved first-version scope |
| Pre-action hook | A named supported control operation, if required, with an explicit result. | Register a real provider interception point; reject unsupported requirements. | Investigate later |
| Interrupt / steer / resume | Explicit operations or handle methods. | Implement only supported lifecycle semantics. | Investigate later |

System instructions are input configuration, not a special outgoing event. Static approval/sandbox settings are policy inputs, not permission request events. An event may report a pending/resolved interaction for display, but it cannot replace the response mechanism.

Do not flatten provider security settings into one misleading “safe” switch. Likewise, a shared `effort` name does not imply equal allowed values, token budgets or model behavior. Decide how provider-native configuration loads from the environment/project; do not inherit it accidentally.

### P04 — One provider adapter; split helpers only when justified (Q04–Q06)

**Revision 3:** D12 now requires basic settings/permissions/logging; P07 proposes their modules. The earlier deferral below is historical. Avoiding a hierarchy of concern-specific adapters remains the recommendation.

Retain the approved two files per provider: `adapter.py` plus `event_mapper.py`. Initially, small request/settings conversion functions can stay in `adapter.py`.

If requirements grow, proposed additions are:
- Shared `execution/settings.py`: owned settings types.
- Shared `execution/interactions.py`: permission/input request and response types.
- Provider-local `settings_mapper.py` or `interaction_mapper.py`: translation helpers.

**Status amendment:** settings.py is subsequently part of the accepted desired tree under D14. interactions.py and provider-local mapper helpers remain future possibilities; D21 keeps initial settings conversion as a function. Do not introduce an EventAdapter + SettingsAdapter + PermissionAdapter + HooksAdapter object hierarchy. Different concerns need clear semantics; they do not each require an independently injected adapter object.

### P05 — Initial reuse approach (Q03, Q07)

Prefer our tiny owned contract with thin integrations to the official Claude Python SDK and, subject to the required control surface, the official Codex Python SDK. Learn mappings from the Python wrapper, capability/control patterns from Triad and boundary organization from AgentDock.

If the Python wrapper later satisfies our chosen contract, version support and reuse terms, it can sit behind our adapter instead. Consumers must still depend on our types. This keeps adoption reversible without committing to writing all harness functionality ourselves.

No library is selected, no license-dependent code is copied and no production maturity is assumed. Do not implement a provider's model/tool loop: let the existing runtime own it.

### P06 — Acceptance evidence when implementation is authorized

Use a small shared fixture suite for the same adapter contract: ordered events, correctly paired tool results, no duplicate completed text, known/unknown outcomes, failure/stream-loss handling and callback failure. Add permission round trips and capability rejection only if those features enter scope. Real provider checks should be explicit and separately configured.

This is future validation planning, not a claim that these checks ran. No tests are needed merely to create these Markdown records.


### P07 — Updated MVP structure and enforcement

**Status, revision 4, amended by D26:** D14/D15 approve the tree and module responsibilities displayed to Sharon, including the ABC approach. D26 subsequently accepts minimal method declarations; logging/error policies and concrete settings remain open. This supersedes the Protocol recommendation and single-file organization while retaining role/provider separation. No Python files have been created.

Paths are relative to `app/src/agent_playbook/`. This is the revision 4 snapshot; the current specification additionally includes agents/agent.py under D25. The two real-provider directories below illustrate later integration, not this deliverable.

```text
agents/
  coder/
    agent.py
    event_handler.py
    models.py
  reviewer/
    agent.py
    event_handler.py
    models.py

execution/
  harness.py
  contracts/
    execution_adapter.py
    event_mapper.py
    event_handler.py
  events.py
  request.py
  result.py
  settings.py
  permissions.py
  adapters/
    fake.py
    claude/                 # later integration
      adapter.py
      event_mapper.py
    codex/                  # later integration
      adapter.py
      event_mapper.py
```

| Module | Accepted responsibility / open detail |
|---|---|
| `contracts/execution_adapter.py` | `ExecutionAdapter(ABC)` with required `run(request, *, on_event)`. Exact return/error/cancellation semantics still Q02/Q10. |
| `contracts/event_mapper.py` | Generic `EventMapper[NativeMessage](ABC)` with required `map(native_message)` returning zero or more `AgentEvent` values. Native type bindings stay inside concrete provider code. |
| `contracts/event_handler.py` | Typed `EventHandler` callable signature; no stateful handler base class required. |
| `events.py` | Shared event payload classes/union. Related event data can share one file; separate behavioral interfaces do not imply one file per field/class. |
| `request.py`, `result.py` | Owned task request and execution outcome; role verdict models remain with the role. |
| `settings.py` | Model selection, workspace, timeout and other approved launch settings. Instructions belong in the request. Exact fields open. |
| `permissions.py` | Typed policy data for supported access, initially workspace read-only versus read/edit as a candidate. Separate static policy from any later interactive decision callback. |
| `harness.py` | Shared wrapper prepares/validates request/settings and composes event logging with the role callback, then invokes the chosen adapter. Reuse the existing observability boundary; no new logging framework. |
| `adapters/fake.py` | Deterministic fixture implementation for validating contracts, delivery and failure behavior without a live model. It does not establish native permission enforcement. |

The common harness passes a composed callback into the adapter. That callback sends normalized evidence to the existing logging/observation integration and to the role handler. This preserves the typed callback boundary without duplicating common logging in each provider adapter. Delivery order and logging failure behavior remain Q09/Q10/Q17. The wrapper does not replace CrewAI scheduling or implement a new model/tool loop.

**Enforcement:** use regular subclassing with `ABC` and `@abstractmethod`. On normal application reload, adding a required abstract method makes an otherwise incomplete concrete subclass non-instantiable. An inherited concrete implementation also satisfies that method. Python does not provide Java-style compilation or verify behavior from method names; use the project's static checker for typed override compatibility and a shared contract suite for semantics. Source: [Python abc documentation](https://docs.python.org/3/library/abc.html).

**Pushback on extension strategy:** adding an event class should ordinarily leave `run`, `map` and `handle_event` signatures unchanged. Add mapper cases and tests for each backend that claims the capability. New event types do not automatically cause ABC errors when a mapper forgets a case. Reserve new mandatory abstract methods for behavior every adapter must provide; optional capabilities should not force fake no-op implementations.

**Permissions:** setting `read_only` in our model expresses intent. The real adapter must configure its provider's supported controls so the runtime enforces the policy, and reject requirements that configuration cannot uphold. It does not implement a separate filesystem-security engine. Working directory alone is not confinement; a reviewer that can write via shell is not read-only merely because an edit tool is disabled. Exact permitted roots, external access and shell/network policies are still Q18.

**Logging:** “log everything” is a product goal to scope, not an already-achieved lossless native transcript guarantee. Recommend recording each normalized event, terminal outcome and failure with correlation. Native diagnostic capture and storage/redaction policy require an explicit decision; do not leak native SDK objects into role handlers to obtain logs. Existing logging/context work remains its own integration.

**Delivery reality:** with actual provider adapters excluded, this increment delivers a reusable, tested foundation. Real Claude/Codex runs and their enforced permission behavior become an integration acceptance step. Proposed default is to defer their native mapper implementations too (Q20), while delivering the shared mapper contract now.

**Deferred unless needed:** generic hook registry, per-setting adapters, permission-adapter hierarchy, dependency-injection container, durable event bus, UI, session replay, multi-turn controls. Keep the separation of concerns so these can be introduced deliberately; do not build placeholders for them now.

### Permission clarification evidence — revision 4

The provider's permission system is the enforcement mechanism for supported tool operations. The adapter owns translating our intent into that system and verifying coverage. Additional custom enforcement is not automatically required.

Claude distinguishes tool availability from auto-approval: `tools` configures the built-in tool set; `allowed_tools` pre-approves listed tools and does not itself remove the others; `disallowed_tools` blocks tools/rules. An allow rule alone is not proof of exclusive folder access.

Path-scoped file rules can govern built-in file operations. If shell commands/scripts are available, process-level filesystem limits need the supported sandbox configuration. Claude's shell sandbox covers shell commands and children, while built-in file tools follow permission rules and external tools/processes have their own coverage. Do not claim a sandbox covers every tool automatically.

Illustrative responsibility split, not a finalized configuration:

| Our requested policy | Adapter work | Runtime work |
|---|---|---|
| Reviewer may read approved project files and may not edit | Select appropriate tools and path/permission rules; remove or constrain other enabled routes | Reject unavailable/disallowed operations under those controls |
| Coder may read one directory and write another | Translate allowed roots into supported native controls; reject unsupported scope | Apply file-tool rules and any required process sandbox |

For the simplest reviewer scope, a truly restricted read-tool set can be sufficient for the enabled tools; no custom edit-blocking engine is inherently necessary. Do not confuse this with `allowed_tools=["Read"]`, which has different semantics.

Sources checked 2026-11-14: [Claude Python options](https://code.claude.com/docs/en/agent-sdk/python), [permission rules and paths](https://code.claude.com/docs/en/agent-sdk/permissions), [sandbox coverage](https://code.claude.com/docs/en/sandboxing). No native integration was run. Specific policy fields and configurations remain open.

## Autonomous MVP decision — revision 5

| ID | Decision | Status and rationale |
|---|---|---|
| D16 | Execute autonomously under configured permissions; no human approval prompts or wait-for-human state. | **Approved.** Sharon wants autonomous execution or failure. If an approval cannot be resolved automatically under the configured policy, fail clearly; human responses through CLI/UI are future scope. |
| D17 | Do not introduce a separate tool/policy contradiction engine that blocks authors' workflow choices. | **Approved.** Authors own their combinations. Typed input/configuration checks and accurate provider capability reporting remain distinct; this does not bypass native permissions. |

| ID | Question | Status / answer |
|---|---|---|
| Q24 | Should the MVP wait for a human to answer an SDK permission request? | **Answered:** no (D16). Later, an adapter may route such a request to CLI/UI and return the person's decision to the runtime. |
| Q25 | Does every automatic native permission denial fail the entire execution? | **Answered for the shared policy · D60.** Deny a call requiring human approval immediately. The agent may use a permitted alternative. If blocked work prevents completion, return a failed outcome. Stage 05 verifies native feedback. |

## Design direction clarification — revision 6

| ID | Decision | Status / rationale |
|---|---|---|
| D18 | “Both” refers to tool configuration categories, not automatic versus human approval. | **Approved clarification.** Sharon names tools, allowed tools and disallowed tools. Do not artificially conflate those meanings; exact initial fields/defaults remain Q26 because using only a subset was also mentioned. D16 remains unchanged. |
| D19 | Design the shared execution system in small steps before role-specific implementation. | **Approved approach.** Coder/reviewer are grounding examples. A standalone reviewer and later a combined workflow may validate the design, but neither should redirect the immediate discussion into role implementation. |

| ID | Question | Status / next step |
|---|---|---|
| Q26 | Which tool, auto-approval and denial controls belong in the initial settings? | **Answered for M1 · D58–D60/D64/D68–D71.** All three collections, defaults and scoped ToolRequest entries are pinned. Stage 05 verifies native access limits. |
| Q27 | What is the order of the remaining design work? | **Answered · D20/D40/D41.** M1 is accepted. The remaining checkpoints are harness/fake, standalone DemoAgent and maintained CrewAI workflow. |
| Q28 | Are the contracts all called by the adapter? | **Answered · D26/D63/D75.** The harness calls run. The adapter prepares its invocation, uses its resolver and mapper, and awaits the supplied callback. The harness owns local lifecycle notifications. |

### P08 — Incremental design plan

**Status: Design sequence approved (D20), revision 7.** The six-step order is accepted. Minimal declarations are subsequently accepted under D26; event/request/result payloads, settings and failure policies remain unresolved. The plan does not authorize implementation or select a concrete provider SDK. Step 1's ownership/wiring direction is accepted under D22; step 2's declarations are accepted and its remaining behavioral details carry into steps 3–5.

| Step | Design topic | Concrete output / completion condition |
|---|---|---|
| 1 | Ownership and one execution's call flow | Agree who creates the request, who invokes the adapter, who maps native output, who delivers/logs events and who returns the result. Confirm the standalone-agent entry path. |
| 2 | Behavioral contracts and request/result boundary | Define the minimum ExecutionAdapter ABC, EventMapper ABC and EventHandler signature, plus the request/result roles. Add required methods only when behavior demands them. |
| 3 | Shared events | Settle the initial event names and essential payloads, correlation/ordering, text versus final completion, tool evidence and the relationship between terminal events and returned results. P01 is the starting candidate, not an approved schema. |
| 4 | Settings, tools and permissions | Define basic configuration and keep available tools, automatic approval and denial distinct. Specify provider translation and unsupported-setting behavior; no new contradiction engine or human approval scope. |
| 5 | Failure handling and logging | Settle execution lifetime, delivery failures, cancellation/timeout behavior where required, terminal status, logging scope and observability failure handling. Clarify a denied tool versus a failed execution. |
| 6 | Acceptance criteria and implementation increments | Write a bounded future build plan and shared contract checks, reconcile affected canonical designs (C01), and identify the separate native integration stage. Start with a deterministic adapter, then a standalone role exercise, then a combined workflow when real integrations are available. |

Each step should close its own questions and update the two records. Return to an earlier step when later evidence exposes a conflict; notify Sharon before changing an agreed decision. Avoid picking all fields, defaults and edge-case policies now.

**Step 1 call-flow direction (accepted under D22; minimum declarations accepted under D26, failure details still open):**

1. A caller invokes an agent role with a task; the caller can be a standalone script or, later, a workflow.
2. The role calls the shared harness with an execution request and its event handler.
3. The harness performs its agreed setup/validation and calls the chosen adapter's `run`, supplying a callback that connects logging and role delivery.
4. The provider adapter starts/uses the native runtime. As native messages arrive, it calls its event mapper; each mapped event is delivered through the supplied callback.
5. The adapter returns the execution result through the harness to the role. The role interprets/validates its own domain output, such as a reviewer verdict. CrewAI retains workflow-level routing.

The sequence describes ownership, not a final failure-handling algorithm. Logging order, exception policy and exact data fields remain in later design steps. The native runtime retains its own model/tool loop; the adapter consumes its output.

| Contract | Implemented/provided by | Called by |
|---|---|---|
| ExecutionAdapter ABC | Concrete provider adapter; deterministic implementation for tests | Shared harness |
| EventMapper ABC | Provider-specific event mapper | Its provider adapter |
| EventHandler callable | Caller/role, composed with logging by the harness | Adapter receives and invokes the supplied callback |

**Settings translation pushback:** do not add a SettingsAdapter interface simply because there is an `ExecutionSettings` model. Translation belongs inside the provider integration and can begin as a small function; split a private mapper module if its complexity later justifies it. Separate behavioral interfaces remain appropriate for replaceable execution and event mapping. No new class hierarchy or generic mapper framework is required by this plan.

**Use-case discipline:** keep coder read/edit and reviewer read as examples when evaluating a proposed capability. Do not specify their prompts, full verdict schemas, routing or orchestration before the shared boundaries. “Reviewer first” is a later validation sequence, not permission to implement a reviewer now.

**Delivery boundary:** real Claude/Codex adapters are still excluded from the current foundation delivery. A fake adapter can validate contract behavior, not real provider capabilities or permission enforcement. An actual reviewer powered by Claude/Codex necessarily depends on a later native integration step; the design plan must label that dependency rather than imply a working live workflow already exists.

## Plan acceptance and adapter-selection discussion — revision 7

| ID | Decision | Status / evidence |
|---|---|---|
| D20 | Accept P08's six-step design sequence and proceed with execution ownership/call flow first. | **Approved.** Sharon explicitly agrees with the design plan and says to move forward. This authorizes continued design, not runtime implementation or implicit acceptance of unresolved schemas. |
| D21 | Keep settings conversion inside the provider integration as a small function; grow the organization if complexity warrants it. | **Approved.** Sharon explicitly agrees with the pushback. No separate SettingsAdapter interface now. |

| ID | Question | Status / next step |
|---|---|---|
| Q29 | Is a separate SettingsAdapter interface needed now? | **Answered:** no (D21); basic provider-specific conversion belongs within the existing adapter boundary. |
| Q30 | Where and how is a concrete adapter selected? | **Answered at mechanism level (D22).** Configuration names a provider; application assembly uses a small factory and injects the adapter into the shared harness. Exact selection scope/defaults, constructors and lifetime remain open. |
| Q31 | What does our harness mean and own? | **Answered at responsibility level (D22).** Common setup/validation, event logging/delivery composition, adapter invocation and result return; native model/tool loop stays in the provider runtime. Detailed lifecycle/error policy remains unresolved. |

### P09 — Harness and adapter selection

**Status: Selection/wiring direction approved under D22, revision 8.** Sharon accepted the harness/selection explanation and requested progression to the contract. Exact YAML fields, constructor parameters, selection scope/defaults and object/session lifetime remain open. The illustrative code is not implementation or approval of every detail.

The harness is an ordinary Python object in the application process. It holds the small shared work around agent execution: agreed request preparation/validation, connecting event logging and role delivery, invoking the adapter, and returning the result. It does not choose model/tool actions, replace a provider's native loop, or schedule workflow steps.

The provider adapter owns SDK configuration translation, native invocation and stream handling, provider event mapping, and provider-specific cleanup. Common behavior belongs in the wrapper only when it is actually shared; provider details must not migrate into the wrapper. No new server, dependency-injection framework or observability broker is implied.

**Accepted selection mechanism (D22), with example labels still illustrative:**

1. Application configuration provides a simple provider choice, such as `claude`, `codex` or `fake`. These are illustrative labels, not an approved YAML schema.
2. Existing application assembly reads the selection. A small explicit factory function constructs an implementation of `ExecutionAdapter`; it can begin within assembly rather than a new registry framework.
3. Assembly passes the selected adapter object into `Harness`, then passes that harness into the agent role.
4. The role calls the same execution API regardless of provider. The harness delegates to the injected adapter without importing/selecting concrete providers in its execution method.
5. Unsupported provider names or required capabilities produce a clear configuration error rather than silent fallback.

Illustrative Python construction only; these runtime classes are not implemented:

```python
# Application setup; provider choice comes from configuration.
adapter = create_adapter(provider="claude")
harness = Harness(adapter=adapter)
reviewer = Reviewer(execution=harness)

# Later, inside the reviewer:
result = await self.execution.run(
    request,
    on_event=self.handle_event,
)
```

`create_adapter` would return `ClaudeAdapter`, `CodexAdapter` or the deterministic implementation according to the configured choice. Exact constructor parameters and where each settings value belongs are decisions for steps 2/4, not settled by this illustration.

**Alternatives and rationale:**

| Option | Assessment |
|---|---|
| Role imports and constructs ClaudeAdapter/CodexAdapter | Not recommended: binds role logic to provider construction and makes replacement/test injection harder. |
| Harness.run switches on provider names and imports SDK implementations | Not recommended: mixes common execution behavior with application assembly/provider selection. |
| Configuration + small assembly factory + injected adapter | Chosen direction (D22): follows the existing assembly boundary and keeps provider choice explicit. |
| Plugin discovery/container or dynamic provider routing on every event | Not needed for the current requirements; adds lifecycle and configuration complexity. |

**Selection scope remains open.** A single application default is the smallest configuration. Per-role choices would allow, for example, a reviewer using one provider and a coder using another without changing role code; each can receive a separately configured harness. A global singleton is not proposed. Decide actual adapter instance/session reuse separately—this example does not promise that adapters are reusable, concurrent or session-sharing.

**First increment:** select the deterministic adapter while developing the shared foundation. The concrete Claude/Codex choices become executable only in the separate native integration stage.

## Execution wiring acceptance and contract draft — revision 8

| ID | Decision | Status / evidence |
|---|---|---|
| D22 | Accept the execution ownership/call-flow direction and configuration-selected adapter injection described in P08/P09. | **Approved direction.** After the harness/selection explanation Sharon said it was good, that he understood, and asked to progress to defining the contract. This accepts the relationship between assembly, role, harness, adapter and mapper; it does not settle exact constructors, YAML fields, default/per-role selection, instance/session lifetime or the new P10 signatures. |

Step 1 is sufficiently agreed to proceed to step 2. Its unresolved lifecycle and configuration details remain assigned to steps 4/5 rather than being treated as implementation decisions.

### P10 — Minimal behavioral contracts

**Status: Minimal declarations accepted under D26, revision 12; not implemented.** D23 confirms separation; D24/D25 settle the mandatory role handler and Agent ABC. D26 accepts the adapter run, mapper map and callback shapes below alongside that role contract. Request/result/event payloads and detailed delivery/failure/lifetime policies remain open; publishing suggestions below is not their approval. No runtime Python files are created.

**1. `execution/contracts/execution_adapter.py`**

```python
from abc import ABC, abstractmethod

from ..request import ExecutionRequest
from ..result import ExecutionResult
from .event_handler import EventHandler


class ExecutionAdapter(ABC):
    @abstractmethod
    async def run(
        self,
        request: ExecutionRequest,
        *,
        on_event: EventHandler,
    ) -> ExecutionResult:
        ...
```

The harness calls this method once for one execution. The adapter translates the request/settings into native configuration, consumes the native runtime's output, invokes its mapper, awaits delivery of mapped events, and produces one shared result on normal return. The provider continues to own its model/tool loop. Provider resources acquired for the invocation must be cleaned up on exit; exact failure/cancellation semantics and any longer-lived session ownership remain step 5.

No separate required `start`, `configure`, `stop`, `resume` or `close` methods are proposed now. A future concrete requirement may justify extending the contract; this draft does not rule out those capabilities.

**2. `execution/contracts/event_mapper.py`**

```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from ..events import AgentEvent

NativeMessage = TypeVar("NativeMessage")


class EventMapper(ABC, Generic[NativeMessage]):
    @abstractmethod
    def map(self, message: NativeMessage) -> list[AgentEvent]:
        ...
```

A provider supplies its own native message type to this generic interface. Claude types remain in the Claude integration and Codex types in the Codex integration; the role sees only `AgentEvent`.

Mapping is synchronous local translation, not an SDK call, tool execution or logging operation. One native message may produce zero, one or several shared events. Empty output is permitted for irrelevant native notifications; failures or missing evidence must not be hidden as success. A mapper may keep correlation/assembly state scoped to one execution. It must not mix state between executions. Exact treatment of unknown native messages and end-of-stream evidence remains steps 3/5; do not invent a mandatory flush method without a concrete need.

**3. `execution/contracts/event_handler.py`**

```python
from collections.abc import Awaitable, Callable

from ..events import AgentEvent

EventHandler = Callable[[AgentEvent], Awaitable[None]]
```

Any matching asynchronous function or bound method can serve as the handler, for example `async def handle_event(self, event: AgentEvent) -> None`. The callback is typed against our schema and returns no control decision. Tool approvals, tool results supplied back to the runtime, steering and cancellation are separate responsibilities; an observation callback must not silently become that control channel.

The role passes its handler to the harness. The harness supplies the adapter with a composed callback that connects common logging and role delivery. The proposed MVP delivery policy is to await each callback before delivering the next event from that execution; this gives a simple ordered local delivery path. It can slow our event consumption, but does not guarantee that the native runtime pauses or that its buffering is bounded. It does not imply a queue, replay, exactly-once delivery, or global ordering across concurrent executions. Callback exception/timeout policy and the order/failure behavior of logging versus role handling remain Q10/Q17, to settle in step 5.

**Call-direction illustration inside an adapter, not a real provider implementation:**

```python
for event in mapper.map(native_message):
    await on_event(event)
```

The harness can expose the same `run(request, *, on_event) -> ExecutionResult` shape to roles. It is a concrete common wrapper, not another proposed interface hierarchy. Shared setup/validation stays there; native configuration and native message handling stay in the provider adapter. Synthetic application lifecycle events need not come from a native mapper: step 3 must assign their owner and prevent duplicate terminal events.

**Request/result boundary — proposed responsibility, not a frozen field schema:**

| Shared model | Carries | Deliberately unresolved |
|---|---|---|
| ExecutionRequest | Task/instructions and typed execution configuration needed for one invocation. | Exact prompt/context fields, settings nesting, IDs, serialization and provider-specific options. |
| ExecutionResult | The execution's final shared outcome, with output and diagnostic/usage evidence where available. | Status vocabulary, field names, nullable values, exception-versus-result rules and relationship to a terminal event. |
| AgentEvent | An observation emitted during execution, expressed in our types. | Initial event union and payload schemas; P01 is still a candidate. |

A result returns once when `run` returns normally; events can be delivered many times before it. This does not promise a final result under every exception/cancellation. A reviewer verdict or coder-specific output remains the role's interpretation/validation of execution output, not a required field of every provider adapter.

**Alternatives and rationale:**

| Choice | Reason for this proposal |
|---|---|
| Awaited typed callback | Matches Sharon's requested injected method and accommodates asynchronous event handling without a second consumer API. |
| Async event iterator | Viable alternative, not chosen in this draft: would also require settling how the caller obtains the final result and how wrapper delivery is composed. Revisit if multiple consumers or stream composition become a concrete need. |
| Event-handler ABC | Original P10 recommendation: a typed callable suffices for injection. D24 adds a separate role obligation; D25 accepts P11's Agent ABC to enforce it. Callback typing alone does not enforce that role obligation. |
| Synchronous mapper returning a small list | Keeps translation separate from I/O and handles zero/one/many output events with one required method. |
| Separate settings/permission mapper interfaces | Not introduced: D21 keeps settings conversion within each provider integration. |
| Many speculative lifecycle methods | Deferred until a required capability establishes their semantics; preserves a small initial contract. |

**Question updates:** D26 partially answers Q02/Q08 by approving the minimal declaration shapes. Q10's detailed ordered-delivery/failure policy remains open. Event payloads and terminal-result ownership are the next detailed-design step. The chosen SDK/version and real provider integrations remain outside this iteration.

## Separation clarification — revision 9

| ID | Decision | Status / evidence |
|---|---|---|
| D23 | Keep behavioral contracts separated even when each currently has one required method. | **Approved.** Sharon explicitly asks to retain the separation despite the one-method interfaces. Existing adapter/mapper ABCs and their separate modules remain the target; no extra methods are required merely to justify a class. |

**Schema location:** `execution/events.py` is the already accepted home for the application-owned event types and payload schema (`AgentEvent` and concrete events). The mapper contract imports that schema; each provider implementation translates its native types into it; the handler consumes it. The file's role is settled, but its actual event vocabulary/payloads remain Q01 and are not implemented.

**Scope of the earlier pushback:** the suggestion to use a typed callable instead of another ABC referred specifically to `EventHandler`, already in its own `execution/contracts/event_handler.py` module. It did not propose merging any modules or removing the adapter/mapper ABCs.

| ID | Question | Status / next step |
|---|---|---|
| Q32 | Does Sharon also want EventHandler itself to be an ABC with a required handle_event method, rather than the proposed typed callable in its own file? | **Answered under D24/D25, revision 11.** Agent ABC in agents/agent.py requires handle_event; each role explicitly implements it, even as a no-op. EventHandler is the typed callback passed through the harness. No separate EventHandler ABC is required. |

P10 remains the concrete execution contract draft. D23 confirms separation and the existing adapter/mapper ABC direction; D24 clarifies Q32's role obligation, with P11 accepted under D25 as the mechanism. Detailed lifecycle/failure policies remain open. No new runtime files, event schemas or interface implementations are created in this iteration.

## Mandatory role handler clarification — revision 10

| ID | Decision | Status / evidence |
|---|---|---|
| D24 | Every application agent role participating in this execution boundary must explicitly implement handle_event; an explicit no-op implementation is allowed. | **Approved requirement.** Sharon identifies reviewer/coder/implementer as the implementers and explicitly says every agent must implement the method, even if empty. Provider adapters implement their native event mappers and invoke the supplied callback; they do not implement the role's domain event handling. |

**Q32 resolution:** the intent is a mandatory method on agent roles, not a requirement that each provider adapter implement an EventHandler subclass. The Agent ABC and callback arrangement under P11 are now accepted by D25 (revision 11). The callback can still be passed to `run`; requiring a method on a class and passing that bound method as a callback are compatible.

### P11 — Enforce handling on the agent role; pass a callback to execution

**Status: Accepted design under D25, revision 11; not implemented.** The Agent ABC in agents/agent.py and its required async handle_event(event: AgentEvent) -> None are accepted, with the bound method supplied as a typed callback. This adds one small role-side ABC to the desired design. It does not alter native adapter/mapper responsibilities or finalize P10's remaining execution semantics.

**Accepted arrangement:** `agents/agent.py` defines an `Agent` ABC with the required asynchronous `handle_event` method. All application agent roles in this execution design inherit from it. The existing `execution/contracts/event_handler.py` keeps the typed callback signature. This separates enforcement of the role obligation from execution-side callback delivery.

Illustrative code only (each class would live in its own relevant module):

```python
from abc import ABC, abstractmethod

from ..execution.events import AgentEvent


class Agent(ABC):
    @abstractmethod
    async def handle_event(self, event: AgentEvent) -> None:
        ...
```

Example role implementation, deliberately a no-op:

```python
class Reviewer(Agent):
    async def handle_event(self, event: AgentEvent) -> None:
        pass
```

At the existing execution call site inside the role:

```python
result = await self.execution.run(
    request,
    on_event=self.handle_event,
)
```

The harness composes common logging and role delivery and supplies the adapter with a callback of the same signature. The adapter continues to invoke `await on_event(event)`; it does not require knowledge of the Reviewer or Agent class. `self.handle_event` is the bound method passed as a value; `run` neither defines nor implements that method.

The accepted callback shape connecting the role to execution is:

```python
EventHandler = Callable[[AgentEvent], Awaitable[None]]
```

Here `Awaitable[None]` means that the callback is awaited and supplies no result value. The role-side method uses `async def ... -> None`. An ordinary Agent subclass missing the abstract method cannot be instantiated. ABC enforcement does not verify that a handler performs useful work or that overriding parameter types match; explicit no-op is allowed by D24 and signature compatibility needs static checking.

**No new methods solely for symmetry:** this contract adds only the requested role obligation. It does not define an agent lifecycle, role task schema, workflow scheduler, session API or a generic agent framework.

| Alternative | Assessment / reason |
|---|---|
| Agent ABC requires handle_event; execution receives the bound method as a callback | Chosen under D25: directly enforces the requirement on every participating agent role while preserving the existing callback flow. |
| EventHandler ABC implemented by reviewer/coder roles | Valid alternative, not selected under D25. The Agent ABC already expresses the required role method; an additional handler ABC is unnecessary for the current contract. |
| Typed callback only, with no role-side abstract requirement | Insufficient by itself for D24: describes the supplied function but does not require every agent class to define a handler. |
| Non-abstract inherited no-op handler | Convenient, but does not satisfy Sharon's explicit requirement that each role implement the method itself. |
| Provider adapter implements the role handler | Assistant-mentioned boundary caution, never proposed by Sharon. Sharon explicitly confirmed role/provider separation; the assistant acknowledged that this pushback was misplaced. It is not a rejected user proposal. |

**Pushback:** requiring the method guarantees an explicit implementation point, not useful event processing. Allowing a no-op is consistent with roles that use only the final result. Do not force roles to add logging or fake handling just to satisfy the contract.

**Structure status:** D25 accepts agents/agent.py as an addition to the desired tree in the working specification. The existing role/execution split and separate contracts remain intact. This does not change canonical repository files: C01 reconciliation is still required before implementation. No conflict with native-loop ownership or autonomous-permission decisions was identified.

## Agent ABC acceptance and ownership correction — revision 11

| ID | Decision | Status / evidence |
|---|---|---|
| D25 | Accept P11's Agent ABC in agents/agent.py with required async handle_event(event: AgentEvent) -> None; each participating role explicitly implements it, and execution receives a typed callback. | **Approved design.** Sharon asks whether reviewer/coder must implement the method, says this is needed, and explicitly says to proceed and update both records. This accepts the small role-side contract, including the explicit no-op allowed under D24. It authorizes documentation, not runtime implementation, a repository commit or a PR. |

**Terminology:** an ABC is our Python abstract base class defining required methods. A provider SDK is an external integration library used inside a provider adapter. `Agent` is our application role contract; this discussion is not adopting a new agent SDK.

**Correction to the intervening exchange:** Sharon explicitly rejected the suggestion that provider adapters should implement role-specific handling and stated that the adapter should implement its own execution interface. He had never proposed moving role behavior into providers. The assistant's earlier pushback introduced a problem that was not being proposed; it must not be recorded as a rejected user design. This clarification preserves D03/D04/D22/D24 rather than changing them.

| Component | Required method in the current design | Implementer / caller |
|---|---|---|
| Agent ABC | handle_event(event) | Implemented by each reviewer/coder/other application agent role; supplied through the harness as a callback. |
| ExecutionAdapter ABC | run(request, *, on_event) | Implemented by the selected provider adapter or deterministic implementation; called by the harness. |
| EventMapper ABC | map(native_message) | Implemented by each provider's mapper; called by that provider's adapter. |
| EventHandler callback type | No class method to implement | Describes the asynchronous function/bound method passed as on_event; the adapter awaits the supplied callback. |

The role's requirement to implement `handle_event` does not add `map` or the execution-adapter `run` method to that role. Concrete agents will need their own task behavior, but its shared interface is not specified by this decision.

**Reason and alternatives:** the small Agent ABC directly enforces Sharon's explicit role-method requirement. Callback-only typing cannot enforce that requirement on agent classes. A separate EventHandler ABC could express a handling capability, but adds no required behavior beyond the accepted Agent contract here. An inherited default no-op would remove the explicit implementation requirement and is therefore not the selected design.

**Pushback and extension boundary:** the Agent ABC is justified by the current mandatory method; future permissions, system behavior or hooks do not need placeholder methods now. Sharon's mention of those future capabilities is exploratory. Add a required role method only when its behavior, owner and use case are defined, and explain the effect on existing role implementations before changing the contract. Configuration values can remain typed data rather than becoming methods. Existing native permission enforcement and the unattended MVP remain unchanged; this is not approval of an interactive permission handler.

**State of the design:** Q32 is answered under D25. The role-side contract and its callback connection are accepted. P10's exact execution request/result fields, event payloads, delivery/failure semantics and native SDK choices remain open. The next design topic is the shared event schema, after resolving any remaining contract questions. No implementation has started.

## Three-ABC approval and design review — revision 12

| ID | Decision | Status / evidence |
|---|---|---|
| D26 | Approve all three ABCs together: Agent.handle_event, ExecutionAdapter.run and EventMapper.map, with the minimal declaration shapes in P10/P11 and the typed callback wiring. | **Approved design.** Sharon explicitly says he agrees with the previous explanation and likes all three ABCs, and asks to add that approval to both records. This settles the interface choices; it does not implicitly select P01's event catalogue, unresolved payload fields, statuses, failure policies or SDK versions. No implementation is authorized. |

**Naming clarification retained:** a “provider mapper” is the concrete ClaudeEventMapper or CodexEventMapper implementing EventMapper. It is not a new layer. Prefer the explicit names in explanations. EventHandler is the callback type, not a fourth ABC; Harness is the existing concrete shared wrapper.

**Review coverage and limits:** both working records were reread in full, together with the visible conversation and the current canonical architecture, project structure and design contract. The original inaccessible shared transcript remains unavailable; the earlier handover is a reconstruction. This was a design/document review, not a runtime test, provider parity check or fresh verification of every upstream library claim.

### Review findings

| Finding | Evidence / consequence | Status and recommendation |
|---|---|---|
| F01 — Stale approval labels | H12 still called the generic agent base exploratory; P02/P03 still treated the callback as proposed; H08/P04 obscured the later settings decisions; Q02/Q08 and A04 lagged current contract approvals. The fake's inclusion was approved in D14/D20 while some prose still called all of it proposed. | **Corrected documentation drift.** Preserve historical rationale and distinguish the now-approved narrow choices from still-unselected registries, role catalogues, advanced controls and native mapper scope. |
| F02 — Completion has more than one representation | P01 proposes ExecutionFinished carrying ExecutionResult, while run returns a result. Lifecycle ownership and behavior on callback/transport failure are not finalized. | **Open: Q01/Q02/Q10.** Before implementation, assign one owner for local lifecycle/terminal emission and define result/event agreement. Recommendation for step 3: consider harness-owned local start/finish around adapter execution, while adapter/mapper report native evidence. This ownership detail is a proposal, not approved by this review. |
| F03 — Awaiting delivery does not control the native runtime | Callback invocation is awaited, but a native process may continue producing messages or performing actions. Error, cancellation and buffering behavior depend on integration details. | **Open: Q10/Q06/Q30.** Ordered local delivery is not a native pause, safety gate, bounded native buffer or exactly-once guarantee. Define what happens when a role handler, logger or native stream fails; do not add a queue or retry framework by default. |
| F04 — Permissions/settings have direction but not an executable schema | Available tools, automatic allow rules and deny rules have distinct meanings; SDK/version and capability coverage are unselected. D16 settles unattended execution, not every native tool-denial outcome. | **Open: Q03/Q04/Q18/Q25/Q26.** Pick a small initial policy and per-provider compatibility rules. Preserve unsupported-policy reporting and native enforcement. No second permission engine or human approval wait is introduced. |
| F05 — Working design and canonical records have different approval status | Current architecture acknowledges the execution-event refinement as exploratory; current structure has no accepted agents folder and still labels role/harness details exploratory. | **Open: C01/Q12.** This is a pending canonical promotion/reconciliation, not evidence of broken runtime code. Present the exact logical updates and obtain the scoped guarded-document approval before editing those records. No guarded file, code or Atlas change made here. |
| F06 — Agent's task entry point is not specified | Agent.handle_event enforces observation handling; it does not define how a workflow or script supplies the task and receives a role result. P08's flow presumes such a call. | **Open: Q33.** Define that entry path during detailed design. It may be a role-specific method; do not add a second Agent ABC method purely for symmetry. |
| F07 — Role helper files may duplicate a small method | The accepted tree includes both a role's agent.py and event_handler.py, while the role class must implement handle_event. No delegation responsibility has been specified. | **Open: Q34.** Keep the approved tree unchanged in this review. Recommendation: let handle_event delegate to a helper only if there is real logic to separate; avoid two competing handler contracts or empty scaffolding. Any removal/change to the accepted structure must be presented first. |
| F08 — A fake establishes only local contract behavior | D13 excludes real native adapters; D14/D20 include a deterministic foundation. Native mapping and enforcement cannot be verified by fake events alone. | **Scope clarified, not expanded.** Shared-contract acceptance and real-provider integration acceptance must remain separate. Q20 still covers concrete native-mapper delivery; use representative native fixtures and explicit live validation when native integration is authorized. |
| F09 — Logging/context and mutable state need an agreed connection | The harness composes logging and role callbacks; IDs, context propagation, adapter/role reuse and mapper state lifetime are not fully declared. Separate logging/context work already exists. | **Open: Q09/Q17/Q30.** Reuse that work rather than define another context or tracing system here. Decide invocation-level state/correlation before concurrent reuse; do not infer safety from an async method or shared event names. |

**Interface enforcement limitation retained:** ABCs prevent instantiation when an abstract method remains unimplemented. An inherited concrete method can satisfy an ABC; the requirement for each concrete role to explicitly implement handle_event is also a project convention, not automatic proof supplied by Python for every descendant class. No-op is deliberately valid. Static checking covers compatible signatures, and behavioral acceptance covers mapping/results; an ABC alone proves none of those semantics. No custom metaclass or inheritance policing is proposed.

### Additional open questions identified in review

| ID | Question | Status / next step |
|---|---|---|
| Q33 | How does a workflow or standalone caller invoke an agent task and receive its role-specific result? | **Open.** Define the entry path and inputs/output ownership. Keep separate from execution-adapter run; a new generic Agent method is not automatically required. |
| Q34 | What does each role's event_handler.py own beyond the role's required handle_event method? | **Open.** Clarify delegation versus unnecessary empty/duplicated files; accepted tree unchanged pending that decision. |

### Assessment and next design boundary

**Assessment: good architecture foundation; ready for detailed design; not ready for runtime implementation.** The split is consistent: roles own their task interpretation, adapters own provider execution, event mappers translate native evidence, the harness shares local wiring, and CrewAI retains workflow scheduling. One-method ABCs are justified by the explicit interface requirements. This design does not need another abstraction hierarchy.

The main work now is semantics rather than more folders/classes. Continue the accepted sequence with one representative invocation and the initial shared event schema, including terminal-result ownership (F02). Then settle basic settings/permissions and failure/logging/lifetime rules. Close the role entry-point question and perform canonical reconciliation before an implementation plan is declared ready. Long-term session control, UI, queues/replay and richer hooks need not be designed to complete this MVP.

**Review recommendations are not new approved decisions.** D26 is the new approval. F02–F09 remain findings/open items unless already governed by an earlier decision. This review neither selects an external library nor starts an implementation.

### Canonical source snapshot for this review

Read from the repository default branch on 2026-11-14. These are file blob SHAs, not implementation commits or release pins.

| Source | Blob SHA | Review use |
|---|---|---|
| [architecture.md](https://github.com/SharonLanger/agent-playbook/blob/main/designs/architecture.md) | e017cfc0389390654fe5283ad34882c1df0a89ba | Confirms ownership, native-boundary rules, failure reporting and exploratory event refinement. |
| [project-structure.md](https://github.com/SharonLanger/agent-playbook/blob/main/designs/project-structure.md) | 8f7f8422e9a5352d201d4c4cb00c56bb5f598e26 | Confirms canonical folder ownership and pending role/harness promotion. |
| [design-contract.md](https://github.com/SharonLanger/agent-playbook/blob/main/designs/governance/design-contract.md) | af403b5c993820fa7ca333b310762f409bc64e54 | Confirms approval/state distinctions and canonical reconciliation process. |


## Parallel milestone planning and PR authorization — revision 13

These entries record the subsequent discussion, separately from the detailed recommendations drafted for review. The historical D08 ban on creating a PR is amended only for this documentation PR; no runtime or merge approval follows.

| ID | Decision / status | Evidence, rationale and alternatives | Consequences |
|---|---|---|---|
| D27 | **Approved planning boundary:** pursue execution design in parallel with Stage 02; defer its context/Langfuse concerns from the first foundation work. | Sharon explicitly wants parallel designs and says to ignore context/Langfuse-related additions for now, assuming later support. Waiting for all observability work would unnecessarily block independent contracts; creating substitute context/tracing infrastructure would compete with that work. | Keep shared seams open; do not add context fields, tracing/export or a new logger here. Recheck actual application contracts before workflow integration. This does not repeal D12's logging requirement. |
| D28 | **Accepted direction:** plan shared execution foundation, then a simple deterministic agent, ending with invocation through maintained CrewAI infrastructure. | Sharon proposes everything around native integrations first and a simple deterministic agent; accepts progressing with a design PR. A real reviewer/coder first would force SDK and role details before the shared boundary. | Four checkpoints are now drafted as S04.M1–M4; their exact allocation/acceptance criteria await review. They organize D20's design topics rather than claiming those questions are already answered. |
| D29 | **Approved exclusion/clarification:** later native integration includes SDK plus actual provider adapter, concrete event mapper, settings/permissions translation and lifecycle verification. | Sharon agrees that the later work is not merely calling an SDK and explicitly keeps actual adapters outside the foundation. No extra global stage is required by this clarification. | Q20 answered. Keep the roadmap unchanged as explicitly requested. Stage 04/05 reassignment remains a working suggestion requiring later sequencing review. |
| D30 | **Accepted fake fidelity requirement:** exercise mapping and shared event delivery with useful representative behavior. | Sharon explicitly agrees the fake must reflect real integration and test the mapper. He suggests a count of tools and random numbers selecting events. Fixed scripts are recommended for reproducibility; random variation is still exploratory. | Fake native messages → fake mapper → shared events must be covered. Exact script/input/event counts, random generation and timing are Q36. A fake cannot prove native permissions or parity. |
| D31 | **Authorized now:** create a draft repository design PR with permanent organized records, milestones, history/references and drift prevention. | Sharon explicitly says to create it after discussing the PR modeled on #43. Earlier standalone files must not become competing active specifications. | This package becomes the active home; preserve original revision-12 bytes as history. No roadmap/guarded-meaning change, runtime implementation, dependency adoption or merge. D08's earlier no-PR restriction is amended for this scope only. |
| D32 | **Approved process:** milestone boundary changes originate in the milestone plan and are verified against existing decisions/specification before application. | Sharon's latest instruction explicitly adds milestone boundaries and plan-first checking. Changing implementation first and retrospectively adjusting records would defeat drift prevention. | Use the plan's Pending → conflict/approval check → coordinated application protocol. Read the full active spec/board before each iteration. A pending proposal does not authorize itself. Preserve superseded decisions and reasons; update all affected current records together. |

### New questions and deferred dependencies

| ID | Question | Status / owner / next step |
|---|---|---|
| Q35 | How does independent agent execution connect to the shared context model, especially without a workflow invocation? | **Deferred to context/execution coordination before integration.** Stage 02 owns context data/propagation; this track owns agent runtime lifetime. Do not invent workflow identifiers or a duplicate context model. Reinspect the actual merged contract before S04.M3/M4 needs it. |
| Q36 | What fake script, input/count, demo delay and optional variation should the first exercise expose? | **M2 portion closed.** The [M2 board](m2-fake-execution/decisions.md#open-questions) records the agreed deterministic script and fixtures. The [M3 boundary](milestone-plan.md#s04m3--one-deterministic-application-agent) retains the optional demo timing question. |
| Q37 | When and how should the global Stage 04/05 descriptions be reconciled with this foundation-first direction? | **Deferred — deliberate roadmap review before implementation lock.** Sharon explicitly instructed that the roadmap stay unchanged now. No added stage or sequencing amendment is approved here. |
| Q38 | Where does actual execution-event logging join this path, and what counts as acceptance? | **Deferred integration requirement; detailed policy open (Q09/Q17).** D12 stays required. A test event recorder establishes local delivery only, not persisted/correlated logs or successful export. Coordinate with the separate logging/context track; no new backend in these checkpoints. |

Q01/Q02/Q04/Q08/Q10/Q26 remain open in the portions needed for S04.M1. Q33/Q34 remain for the demo entry/helper design. Q03/Q07 and concrete native security behavior can wait for native integration. At revision 13 P01 was proposed. D34 now accepts the names/basic meanings; its payload and outcome policies remain proposed.

### Parallel-work assessment and PR #43 reference

Main inspected: d12b5fc2867d3646b6fab2eb71f1447ff177d8c1. [PR #43](https://github.com/SharonLanger/agent-playbook/pull/43) was open, draft and unmerged at head 11bba581291c1b166973848ea8db6a9e2a142413. Its [entry point at that revision](https://github.com/SharonLanger/agent-playbook/blob/11bba581291c1b166973848ea8db6a9e2a142413/designs/stages/02-langfuse/workflow-integration/README.md) now describes the detailed context/test/implementation-review draft. This package borrows its organization and explicit evidence/status separation; it does not adopt that other track's review-agent procedure or context schema as this track's locked design.

Independent folders support parallel design, not automatic merge or semantic independence. Shared assembly, workflow constructors, configuration, documentation navigation and generated Atlas will require reconciliation. PR #43's data-only context and rejected tracing-broker direction must not be replaced by an execution-owned observability system. Recheck the other PR when those dependencies become relevant.

### Consistency result and limits

- D02–D26's narrow interfaces, role/provider separation, native loop ownership, autonomous execution and minimal adoption remain intact.
- D08's PR restriction is deliberately amended by D31, while its runtime restriction remains.
- D12's logging requirement is retained and scheduled outside the initial foundation integration under D27/Q38.
- Native mappers are explicitly deferred under D29; fake mapping remains included under D30.
- The longer-term role tree is preserved; a demo is the first exercise, not an approved removal of role responsibilities.
- C01 remains open. Q37 tracks the roadmap tension. Neither conflict is resolved by changing a draft's status label.
- Exact milestones, new acceptance suggestions and fake semantics are review proposals. This PR is not implementation acceptance.

The plan's BC01 is the initial draft boundary entry. Later scope changes must first create a Pending BC entry and follow D32. Research findings above are preserved at their original inspection snapshots, not freshly reverified upstream claims.



## Merge-last rule and event catalogue approval — revision 14

| ID | Decision / status | Evidence, alternatives and consequences |
|---|---|---|
| D33 | **Approved: PR #45 remains open and merges last, only after the entire Stage 04 implementation is accepted and merged.** | Sharon explicitly requests this merge order and ongoing design-document workspace. Earlier generic no-merge-without-approval statements did not define this ordering; this adds it. Do not merge at design approval, a milestone checkpoint or as an implementation prerequisite. Keep the README, milestone plan, PR title/body and current records explicit. Final reconciliation and Sharon's explicit merge authorization are still required. |
| D34 | **Approved: initial five event names and basic meanings — ExecutionStarted, TextProduced, ToolCallObserved, ToolResultObserved, ExecutionFinished.** | Sharon reviews the preceding five-event explanation and says the event types are fine. This accepts that catalogue, not all earlier P01 fields/statuses/rules. Q01 is partly answered. A broader initial stream catalogue remains unnecessary for the current agreed baseline; final usage in a result is still an independent open design choice. |

Schema placement is the previously agreed execution/events.py, with AgentEvent consumed by the mapper/callback. Separate behavioral interfaces remain separate files. The shared event payloads do not each need an ABC. Native provider mappings remain later integration; the fake mapper's exact path is still to be designed.

The user also asks what optional incremental text, reported reasoning, usage updates and tool progress mean. The specification now explains these as future possibilities; that request is not approval to add them. No library/model implementation, payload fields, local lifecycle emitter or delivery guarantee was selected. No runtime or merge action is authorized.

Consistency: D33 supplements D31/D32 and is recorded as BC02 in the milestone plan. D34 narrows Q01/P01 within existing M1 scope. D02–D32, native runtime ownership, autonomous permissions, deferred logging and historical alternatives remain intact. Roadmap reconciliation belongs to the separate owner; no other branch is edited.

## Reference-led field proposal — revision 15

D35 — **Approved direction:** Sharon endorses the future-event suggestions, asks to learn event vocabulary from reference projects and keep our owned implementation, and requests one workflow to ground a field proposal. Future categories remain future; no exact field schema, dependency adoption or runtime implementation is approved. This reaffirms D02/D05/D11 and leaves D33 intact.

### P12 — Minimal fields illustrated by a standalone reviewer

**Revision 16 amendment:** D36 accepts the displayed field set and result status vocabulary, renames call_id to tool_call_id, and keeps output. The original proposal below preserves its original names. Missing-ID fallback, emission/delivery guarantees and implementation representation remain open. Within S04.M1's existing event/data design scope; no milestone boundary change. Reviewer reads one supplied file and returns findings. This is a design example, not a new M3 role deliverable or replacement for DemoAgent.

Each event has a fixed `type` discriminator matching its variant. Its other fields are typed per variant, not an arbitrary common dictionary. `AgentEvent` remains the union in execution/events.py. Immutable data is recommended; dataclass versus Pydantic remains Q08.

| Event | Proposed fields beyond type | Meaning |
|---|---|---|
| ExecutionStarted | None yet | Local execution begins; invocation metadata is not repeated in its payload. |
| TextProduced | text_id: str; text: str | One completed text unit. Stable local text ID leaves room to associate future deltas with the completed snapshot. |
| ToolCallObserved | call_id: str or None; tool_name: str; input: JSON object or None | A reported call and available arguments. None means unavailable, not empty arguments. Provider names are descriptive; generic consumers must not infer capabilities from spelling. |
| ToolResultObserved | call_id: str or None; output: JSON value or None; status: succeeded / failed / unknown | Same call ID when pairing is established. Output can carry reported error details. Unknown must not default to success. JSON null/unavailable output is not distinguished in this minimal draft. |
| ExecutionFinished | result: ExecutionResult | Reuse the result model instead of separate terminal status/output copies. Exact result/delivery relationship still requires approval. |

Proposed smallest result shape for this example: status (completed / failed / cancelled / indeterminate), final_text (str or None), error (str or None). Completed means runtime completion, not an approved reviewer verdict. Role findings stay role-owned. Optional structured output and final usage remain separate design choices; no token/cost zero defaults. Cancellation controls and callback-exception guarantees are not implied by the status enum. These names are candidates carried forward from P01, not newly approved behavior.

Example observations: ExecutionStarted; ToolCallObserved(call_id='call-1', tool_name='read_file', input={'path':'calculator.py'}); ToolResultObserved(call_id='call-1', output='<file contents>', status='succeeded'); TextProduced(text_id='text-1', text='Possible division by zero.'); ExecutionFinished(result with status='completed', final_text='Possible division by zero.', error=None). Tool name and IDs are illustrative. A reviewer finding a bug is not an execution failure.

Pairing rules proposed: normalize an evidence-backed native call identity; keep any mapper state local to one invocation. If native evidence supplies no usable pairing key, preserve None rather than guess using tool name or arrival order. Locally generated IDs can label known entities but cannot prove a relationship. Text IDs identify text units within this invocation; duplicate/final-delta handling remains to specify when streaming enters scope.

No workflow ID, correlation ID, Langfuse ID or context placeholder is added. Execution envelope identity, sequence/time and invocation scoping remain Q01/Q09/Q35, to resolve before concurrent consumption/integration; callback association alone is not a global identity guarantee. P01's proposed envelope is retained as an alternative, not silently adopted or rejected. This field discussion deliberately does not implement a second context system under D27.

Alternatives: copying an entire reference catalogue brings session/history/UI requirements; anonymous tool results lose pairing; bool success with a default of false or true loses unknown evidence; one untyped payload loses per-event field checking; duplicating terminal output/status apart from the returned result risks disagreement. Reuse reference patterns selectively. Model/tool loop and permissions remain native-owned.

### Focused source review for P12

Inspected upstream source/docs on 2026-11-14; not installed or run; no version pin or parity certification.

- [UnifiedAgentWrapper event source](https://github.com/PentestGPT-Project/UnifedAgentWrapper/blob/main/unified_agent/events.py): frozen dataclasses and a union; separate text delta/completed text/reasoning, call name/input/optional ID, result output/error, progress and completion. We use its small Python shapes as reference, but recommend unknown-aware result status rather than adopting its default is_error=False.
- [Vercel streamText reference](https://ai-sdk.dev/docs/reference/ai-sdk-core/stream-text): typed text/tool events, tool-call IDs on calls and results, input/output fields and finish/usage information. This is the shared stream reference, not a claim that every harness emits every field.
- [Triad shared types](https://github.com/Triad-Labs-Inc/harness-sdk/blob/main/packages/core/src/types.ts): event union with session/turn identity, sequence, timestamp and history/subscription surfaces. Useful distinction between content and an event envelope; do not import its persistence/session machinery for our callback contract.
- [Vercel harness architecture](https://github.com/vercel/ai/blob/main/architecture/harness-abstraction.md): adapter is the native-runtime translation boundary. No framework or sandbox infrastructure adopted.

InHarness package/source retrieval failed during this focused refresh; its earlier research remains historical and was not freshly verified. No new claims about its current schema are needed for P12.

Q01/Q02/Q08/Q09/Q10 remain open for exact payload acceptance, result semantics, identity/delivery and model representation. Next review can settle these fields before lifecycle emission ownership. The research and proposal do not resolve C01 or authorize implementation.

## Field acceptance and class illustration — revision 16

D36 — **Approved fields:** Sharon accepts the proposed event fields and ExecutionResult status/final_text/error, requests tool_call_id instead of call_id, keeps text_id and delegates the choice of output versus tool_output. Keep output: the containing ToolResultObserved class makes its meaning clear. ExecutionFinished carries result: ExecutionResult, avoiding independently defined duplicate outcome fields. Successful delivery/return consistency and failure exceptions still require lifecycle design. This is within M1's existing boundary; no implementation or merge authorized.

Accepted shape: fixed type discriminator on each event; ExecutionStarted has no additional payload; TextProduced has text_id/text; ToolCallObserved has tool_call_id/tool_name/input; ToolResultObserved has tool_call_id/output/status; ExecutionFinished has result. Tool outcome vocabulary remains succeeded/failed/unknown; execution outcome vocabulary completed/failed/cancelled/indeterminate. Optional input/output/result text/error and nullable tool_call_id retain P12's shape. The question about missing IDs warrants explanation, not an invented backup strategy.

Two independent missing-evidence cases: tool_call_id=None means no established link to a particular call; status=unknown means no established success/failure outcome. Either can occur without the other. These are defensive schema cases, not a claim that standard Claude/Codex tool results routinely omit IDs. If a runtime supplies another reliable item key, a mapper can translate that key to a stable local ID. If it supplies no reliable relationship, inventing a UUID does not establish which call produced a result. Never match by tool name/nearest event alone. Exact selected-provider fallback/error policy remains Q01/Q03/Q10, not settled by the user's tentative backup suggestion.

Events are data classes, not merely enum members. Each carries its own typed fields. An enum can represent a finite status set; a fixed Literal discriminator can identify an event variant without a redundant EventType enum. Frozen dataclasses below are illustrative notation, not a new approved payload-library choice; Python annotations alone do not validate incoming data. Shared JSON values need a proper typed alias/validation at implementation design. AgentEvent remains a union and handle_event accepts that union, not an enum.

Illustrative shape (not runtime implementation):

```python
@dataclass(frozen=True)
class ToolCallObserved:
    tool_call_id: str | None
    tool_name: str
    input: dict[str, JsonValue] | None
    type: Literal["tool_call_observed"] = field(default="tool_call_observed", init=False)

@dataclass(frozen=True)
class ToolResultObserved:
    tool_call_id: str | None
    output: JsonValue
    status: ToolStatus
    type: Literal["tool_result_observed"] = field(default="tool_result_observed", init=False)
```

JsonValue includes null; output's null/unavailable distinction remains deliberately absent from this minimal shape. Other accepted fields are listed in the specification. Exact discriminator spelling, dataclass/Pydantic choice, field validation, temporal ownership and delivery guarantees remain detailed design. Source research from revision 15 is unchanged; no further native capability assertion is introduced.

## Dataclasses and role dispatch approval — revision 17

| ID | Decision | Evidence, alternatives and implications |
|---|---|---|
| D37 | **Approved:** use frozen Python dataclasses for the shared event/result data demonstrated in D36, status enums, and AgentEvent as the union of the five event classes. Role handlers may use match/case to inspect concrete event classes and extract fields. | Sharon explicitly approves the dataclass explanation and reviewer match example and requests recording it. A visitor, dispatch registry, event behavior ABC or method per event is unnecessary now. The existing three behavioral ABCs and typed callback stay unchanged. This settles the dataclass-versus-Pydantic choice for these event/result models, not every future request/settings model. Runtime validation remains a detailed-design task. |
| D38 | **Approved:** do not guess tool-call/result relationships. | Sharon explicitly says not to guess after the missing-ID explanation. A reliable alternate provider key can be normalized; a made-up ID cannot establish a missing relationship. Nullable tool_call_id and unknown outcome remain different cases. Provider-specific handling/rejection when pairing is unavailable remains open. |

Frozen dataclasses are ordinary classes with generated data-oriented methods; they may have methods, but these events carry information while consumers own behavior. frozen=True prevents ordinary field reassignment, not mutation of nested dictionaries/lists. Do not claim deep immutability or automatic runtime type validation. init=False excludes a fixed discriminator from constructor parameters. Exact validation/copy policy belongs to M1 design.

The reviewer example below is approved as an explanation of role dispatch, not as a real reviewer deliverable or a production logging implementation. Related event data remains in execution/events.py; ExecutionResult remains in execution/result.py. The role handler remains in its role class. Shared handling stays in the harness, and individual roles may ignore irrelevant events or implement a no-op. match is convenient, not a mandatory style rule; isinstance is sufficient for one relevant event. A base event class alone would not remove dispatch.

```python
class Reviewer(Agent):
    async def handle_event(self, event: AgentEvent) -> None:
        match event:
            case ExecutionStarted():
                print("Review started")
            case TextProduced(text=text):
                print(text)
            case ToolCallObserved(tool_call_id=call_id, tool_name=name):
                print(f"Tool call {call_id}: {name}")
            case ToolResultObserved(tool_call_id=call_id, status=status):
                print(f"Tool result {call_id}: {status.value}")
            case ExecutionFinished(result=result):
                print(f"Review finished: {result.status.value}")
```

The reviewer finds defects in code; that domain verdict is separate from execution status. No new SDK integration, permission behavior, event type, scheduler, dependency or runtime code is introduced. D33's merge-last rule remains. D37/D38 fit the existing M1 boundary; no scope delta is needed. Historical representation-open statements in P12/revision 16 are superseded for event/result dataclasses by D37, not silently deleted.

Readiness: ready to start the detailed design of S04.M1; not ready to lock it for implementation. Resolve lifecycle emission/terminal-result agreement, ordered callback failure semantics, request/basic settings/permissions, validation and missing-evidence rules within that design. Reconcile C01 and then-current governing sources before lock. Do not require later native integrations or all four milestones to be fully designed first.

## Parallel-delivery prerequisites — revision 18

D39 — **Approved requirement:** Sharon wants milestones to maximize independent progress alongside Stages 02/03, with explicit prerequisite gates for genuinely dependent work. Build usable independent portions and add deferred integration later when it makes sense. Do not require undefined context to construct the independent foundation. This reinforces D27; BC03 records a proposed concrete gate matrix before any scope allocation changes. The suggestion of AgentContext is exploratory, not approval of a new type.

### Alignment checkpoint — 2026-11-15

- Current main inspected at fefe4cc1065642b710a018ecb1088ececde852db. Its roadmap now explicitly permits independently approved Stage 04 foundation milestones before Stages 02/03 finish. Earlier roadmap-awaiting language in this branch is historical; this does not lock M1 or resolve C01/Q12.
- Current main progress and the Stage 02 context design record M4.1 accepted/merged via PR #44 at 942e59344c429454263319e783ea76ad297b7ea6. The data model includes ExecutionContext, nested ObservabilityContext and for_agent(agent_type, agent_run_id), preserving parent correlation without parent mutation. Context existence and tracing completion are different dependencies. This turn inspects documents, not a runtime verification.
- Existing context requires workflow identity; standalone DemoAgent must not invent a workflow merely to satisfy it. Reuse needs and standalone context generalization remain Q35; do not create AgentContext or replace the owning model here.
- Requirements/decisions are consistent at the principle level: D27 defers context/logging integration, D34/D36 events need no context, and D37 representation stays unchanged. BC03 makes M3's standalone scope explicit and proposes M4 dependency gates. Context propagation as new acceptance would need a scoped amendment, not implicit adoption.
- Research evidence for event mapping stays at its recorded snapshots. No new provider parity or context-runtime test claim. Fresh main governance requires per-milestone README/design/test-cases/implementation-plan, a dated alignment checkpoint, pinned handoffs and no changes to active handed-off contracts. No Stage 04 implementation handoff is active in this conversation; other stages' files remain untouched.
- Open now: lifecycle/callback/request/settings/permissions and exact M4 integration boundary. Deferred: standalone context representation and native integrations. No missing external capability blocks drafting M1; only dependent integration must wait. C01 remains an implementation-lock reconciliation gate.

Recommendation: keep four milestones, complete standalone M1–M3 first, gate M4 on specific merged compatible contracts. Do not block on entire Stage 02/03 completion or add empty abstraction placeholders. If a later feature genuinely needs context, track the precise integration slice and owner; revise the plan before moving acceptance criteria. Exact BC03 matrix remains proposed for Sharon's review.

Sources: [roadmap at inspected main](https://github.com/SharonLanger/agent-playbook/blob/fefe4cc1065642b710a018ecb1088ececde852db/designs/roadmap.md), [context design](https://github.com/SharonLanger/agent-playbook/blob/fefe4cc1065642b710a018ecb1088ececde852db/designs/stages/02-langfuse/workflow-integration/01-context-design.md), [stage method](https://github.com/SharonLanger/agent-playbook/blob/fefe4cc1065642b710a018ecb1088ececde852db/designs/governance/stage-milestone-workflow.md). No global files or guarded meanings changed in this iteration.

## Main alignment and milestone-boundary approval — revision 19

| ID | Decision | Evidence and consequence |
|---|---|---|
| D40 | **Approved:** four milestone boundaries and BC03 explicit prerequisites: M1–M3 standalone, M4 integration only after its concrete dependencies are ready. | Sharon says he likes the milestone definition and asks to define all boundaries. BC03 moves from Pending to Accepted/applied. No additional context type, tracing work or native integration is approved. Detail/test/implementation approvals remain separate. |
| D41 | **Approved planning approach:** assess readiness and questions for every milestone, but defer dependent detailed decisions until predecessor outcomes clarify them. | Sharon explicitly asks to avoid deep-diving M2 questions that M1 can answer. Focus detailed design on M1 now; retain later questions/dependencies without creating premature implementation contracts. |

### Alignment checkpoint and source integration — 2026-11-15

User explicitly requests bringing main into the Stage 04 design branch and following the merged rules. Integrate main fefe4cc1065642b710a018ecb1088ececde852db with PR #45 head b3af3dbf038fc4cd36c49f15909fe3b4fed8670c, preserving main's full runtime and other stages. Adopt the Stage Design PR title/notice/index, per-milestone folders, requirement-to-test traceability, incremental approval and frozen implementation handoffs. No Stage 04 handoff is active; no other stage's handed-off documents are edited relative to main.

Outside this stage: designs/README.md, designs/explorations/README.md and designs/atlas/README.md retain main content plus Stage 04 discovery links; designs/progress.md retains main status plus this planning entry; catalog keeps main's Stage 02/workflow-observability data plus the execution-foundation node/source inventory; index.html is regenerated. The exploration index had a textual overlap: keep main's Stage 02 row and Stage 04's own planning link. The catalog is reconciled by ownership rather than taking the old branch snapshot. Charter/principles/architecture/structure/governance/instructions are exactly main's versions; no new guarded logical amendment here. Runtime/application/tests/config and other stage content are exactly main.

Full working records and milestone plan retain prior history; D40/D41 reconcile their current status. Broad sequencing conflict Q37 is resolved by main's roadmap exception; C01/Q12 execution-versus-observability ownership remains an M1 design/implementation-lock issue. Main's approved context exists; standalone foundation does not construct it. Detailed dependency readiness must be checked again at each implementation handoff.

Research supports the accepted small event boundary at its earlier recorded snapshots; no new SDK research or live-provider acceptance is claimed. Scope fits the new charter/principle 9 exception, principles 3/5/9/12/15 and the previously recorded full principle assessment. No secrets, endpoints, runtime dependencies, sandbox access or product behavior change; remaining principles retain their prior applicability assessment. Documentation checks verify source consistency, not native runtime behavior.

Outcome: ready to draft M1 design/test/plan together. M2–M4 boundaries ready, detailed decisions wait for predecessor contracts and actual integration evidence. Exact open questions/readiness are in the milestone plan and canonical README table. No milestone is implementation-ready merely because its boundary is approved.

## Lifecycle ownership and event dispatch — revision 20

D42 — **Approved:** retain the shared event classes and one asynchronous role handle_event callback. The common harness emits ExecutionStarted before invoking ExecutionAdapter.run. On the normal return path, it emits ExecutionFinished carrying the same ExecutionResult that it returns to its caller. The provider adapter and its mapper normalize native content/tool messages; they do not duplicate these local lifecycle notifications. This accepts ownership and the normal-path sequence, not a guarantee of terminal delivery under exceptions.

ExecutionStarted keeps its fixed discriminator and no additional payload now. Its dataclass can gain fields later through an explicit contract change. Optional/defaulted fields can preserve existing construction; required fields or changed meanings require consumer/compatibility review. No prompt, context, timestamp or native turn field is selected here.

The start event describes our local execution boundary. It is not a native Claude pre-turn hook, a permission request, or a veto/control mechanism. An execution may contain multiple native turns. Preparing role-specific instructions belongs before execution; reacting to the notification belongs in the role handler.

Sharon considered separate required onStart/onText/onToolResult methods for visible implementation obligations, then explicitly chose events. Retaining one callback avoids a new mandatory ABC method for every event type and preserves a common observation surface. Roles may delegate to private helpers or ignore irrelevant events; adapters remain role-independent. ABC enforcement requires handle_event, not exhaustive handling of every union variant.

Q01/Q02 are answered for lifecycle emission ownership and normal returned-result consistency. Q10 remains open: callback exceptions, ordering/backpressure, adapter exceptions and terminal delivery on abnormal paths need explicit design. Q06 native hooks/controls remains open. C01 canonical ownership reconciliation is unchanged. This decision fits existing M1 contract/M2 implementation boundaries; no boundary change, runtime implementation or merge is authorized.

## Handler failure and future customization — revision 21

D43 — **Approved MVP policy:** if the agent's handle_event raises an exception, stop local execution processing, perform resource cleanup and propagate the failure to the caller. If ExecutionStarted handling fails, do not invoke the adapter. For later failures, stop consuming/delivering ordinary events and require adapter cleanup. Do not swallow the handler failure or return a successful result. This does not undo already executed tools or guarantee immediate termination of a separate native process; native stop/cleanup mechanics need provider integration evidence.

Sharon selects stop-and-propagate to expose problems during debugging. Continuing after a handler failure risks hiding broken essential role behavior. A configurable policy now adds unnecessary MVP choices. An agent may catch an expected nonessential error within its own handler. Exact exception wrapping, cleanup-error precedence, cancellation and whether to attempt ExecutionFinished through a failed handler remain open; D43 does not silently answer these cases or change adapter-failure semantics.

D44 — **Approved future direction, deferred implementation:** preserve a path to per-agent error behavior. Sharon requests later configuration, potentially via agent context, and possibly an injected error-handler method for code-defined behavior. Context fields, policy names, callback signature and a new Agent ABC method are not selected. Keep current policy ownership in the common execution boundary rather than duplicating it in each provider. This allows later policy injection without changing native event schemas; it is not a promise of zero future contract changes.

Future tracking: revisit configuration versus injected behavior when a concrete agent needs a different failure policy. M1 records the contract and deferred need; M2 implements only D43 after its own design approval. Any future implementation must first receive a milestone-boundary amendment. No additional/final milestone, AgentContext model, placeholder flags or extension framework is added now. This preserves D27/D39/D40 standalone scope and D26's three ABCs.

Q10 is **partly answered** for handler failures by D43; terminal notification after failure, adapter errors, ordering/backpressure, cancellation and cleanup precedence remain open. Q35 context integration is still deferred. Next discussion: whether to attempt ExecutionFinished after the handler fails. No runtime implementation, detailed-design lock or merge is authorized.

## Terminal delivery after handler failure — revision 22

D45 — **Approved:** after handle_event raises, do not invoke that failed handler again with ExecutionFinished. Perform cleanup independently of event delivery and propagate the original handler exception. If the failure occurs while handling ExecutionFinished itself, do not retry it. If ExecutionStarted handling fails, the adapter is never invoked (D43). Completion notification is therefore not guaranteed on a handler-failure path and must not be used as the resource-cleanup mechanism.

Sharon explicitly accepts the recommendation after clarification that this is a Python exception in the role's event-processing code, not an LLM response or a reported tool failure. The alternative was to attempt one final notification through the same handler, which could support role-specific completion behavior but could fail again and complicate error handling. The MVP chooses the simpler original-error path. D44 retains later customization as deferred; no new policy flag or hook is introduced.

ExecutionFinished describes an ended execution with a result, not necessarily a successful result. D42 normal-return delivery is unchanged. Q10 is answered for terminal delivery after handler failure; adapter exceptions with a healthy handler, cancellation, cleanup-error precedence and ordering remain open. Next topic: distinguish adapter exceptions from returned failed execution outcomes. D45 fits existing M1/M2 boundaries and does not authorize implementation, a milestone lock or merging PR #45. Earlier revision-21 open wording is historical and superseded only for this specific question.

## Adapter exception policy — revision 23

D46 — **Approved:** propagate unexpected exceptions from ExecutionAdapter.run after resource cleanup. The common harness must not broadly convert raised adapter exceptions into failed ExecutionResult values. Sharon explicitly accepts the recommendation to propagate. Preserve debugging evidence and distinguish an execution-code/transport exception from an unsuccessful outcome deliberately reported by the runtime.

When the adapter has a supported, explicit runtime-reported unsuccessful outcome, it may return a failed ExecutionResult. D42 then applies: the harness delivers ExecutionFinished with that result and returns it if the handler succeeds. A single failed tool result does not automatically establish failure of the whole execution; the native runtime may recover. Exact provider-specific outcome mapping belongs to later native integration.

Alternative considered: convert every adapter exception to a failed result for one uniform caller return shape. This was not selected because broad conversion risks hiding implementation bugs and losing useful exception diagnostics. The caller must handle both returned outcomes and propagated exceptions. No automatic retries, exception-class hierarchy or new configuration is selected.

Q10 is answered for propagation versus result conversion of unexpected adapter exceptions. Whether a healthy handler receives any terminal notification on this exception path, cleanup-error precedence, cancellation and callback ordering remain open. D45 continues to govern an already-failed handler. Do not infer a synthetic terminal result or new error event from D46. Existing M1 contract/M2 harness boundaries, D44 future customization and guarded ownership reconciliation are unchanged. No runtime implementation, milestone lock or merge is authorized.

## Terminal notification on adapter exceptions — revision 24

D47 — **Approved:** if ExecutionAdapter.run raises, skip ExecutionFinished even when the role handler remains healthy. Run cleanup independently and propagate the adapter exception under D46. Do not fabricate a failed ExecutionResult solely to send a terminal notification. If the adapter returns a result, including a reported failed outcome, D42 normal delivery applies; if the terminal handler then raises, D43/D45 propagate that handler failure without retry.

Sharon explicitly accepts this recommendation. The alternative was to construct and send a failed terminal event before propagating the exception, providing a final notification but introducing result conversion and another potential handler failure. The MVP chooses one simple distinction: returned result permits terminal notification; raised exception propagates without it. Consumers must not assume every ExecutionStarted has a matching ExecutionFinished, and cleanup cannot rely on that event.

Q10 is now answered for terminal notification on adapter exceptions. Cleanup-error precedence, cancellation and ordering remain open. D44 future customization remains deferred. This closes an existing M1/M2 contract question without changing milestone scope, adding a new event or authorizing implementation or merge. Revision-23 terminal-delivery open wording remains historical.

## Cleanup failure precedence — revision 25

D48 — **Approved:** when an execution/handler exception is already propagating and cleanup also raises, preserve the original exception as primary with its original traceback, and retain the cleanup failure as additional inspectable diagnostic information. Do not replace the original failure or silently discard the cleanup failure. If cleanup is the only exception, propagate that cleanup exception normally.

Sharon explicitly accepts the recommendation after clarification that exception propagation and logging are separate. The failures occur in the same execution but this does not prove that one caused the other; diagnostics must not assert false causality. Future logging should expose both failures, but retaining both must work without a logging integration. Exact Python attachment/representation remains a detailed implementation-design choice; no custom exception framework, ExceptionGroup or logging subsystem is selected.

Alternatives considered: an error group exposes both equally but complicates caller handling; propagating only cleanup is simpler but hides the original problem. Keep the primary exception for understandable debugging while making the secondary failure visible. D43–D47 propagation and terminal-delivery decisions remain unchanged. Q10 is answered for cleanup-error precedence; cancellation, delivery ordering and the concrete diagnostic representation remain open. This fits current M1 contract/M2 harness scope, with no new milestone, runtime implementation, design lock or merge authorization. Earlier cleanup-precedence open statements are historical.

## Sequential event delivery — revision 26

D49 — **Approved:** deliver callbacks sequentially within one execution. Await completion of the current handler invocation before delivering the next event. Preserve mapped event order, including the order of events returned by one mapper call. Do not launch event callbacks as independent background tasks. D43 stops further ordinary delivery if a callback raises; D45/D47 govern terminal suppression. Different executions may progress concurrently; no global order or serialization across executions is promised.

Sharon explicitly requests sequential delivery. Concurrent callbacks could process independent work faster but complicate ordering, role state and failure handling. The MVP chooses predictable local delivery without adding a queue, replay or concurrency framework. Awaiting the callback does not guarantee that a separate native runtime pauses or that its buffers are bounded.

The accepted D26 asynchronous handler contract remains unchanged: async handle_event(event) -> None, invoked via await. Async describes how waiting can yield to other tasks; it does not require overlapping callbacks. A handler containing only ordinary synchronous operations can still be async def without an internal await. Blocking I/O or CPU-heavy work inside such a handler can block the event loop; specific offloading belongs to the implementation needing it. Await waits for work performed or awaited by the handler, not untracked background tasks it starts.

Sharon asks whether both sync and async handlers should be supported. Recommendation, not a new approved interface: retain the existing async-only public callback and avoid auto-detecting mixed return types or adding a synchronous overload. An explicit wrapper can be considered later if a concrete synchronous integration requires it. No dual-mode callback contract, handler timeout or cancellation policy is selected by D49.

Q10 is answered for per-execution callback sequencing. Cancellation, slow-handler timeout policy and concrete cleanup diagnostic representation remain open. M1 specifies the contract; M2 verifies it with the fake adapter/mapper. Existing milestone boundaries and prerequisites remain unchanged; no runtime implementation or merge is authorized.

## P13 — observation callbacks and runtime-control hooks (Proposed, 2026-11-16)

Sharon wants to evaluate adding a hook that can run agent-owned code and affect execution before the runtime proceeds, including supplying context. This is a proposal discussion, not approval of a new contract. BC04 in milestone-plan.md records the pending boundary delta first.

Clarification: D49's adapter awaits local observation delivery; there is no approved detached event-worker queue. A separate native process may nevertheless continue. A callback that returns None cannot express a typed decision or contextual response to that process. Waiting for observation handling and waiting at a native control checkpoint are distinct guarantees. Sequential delivery preserves received/mapped order; it does not repair an incorrectly ordered native stream or invent missing pre/post pairs.

Recommendation: retain async handle_event(event) -> None for observations; design one optional async hook request/response boundary for a native pre-tool checkpoint. The native runtime invokes its hook, the adapter maps the request, awaits agent code, translates the reply, and returns it through the SDK before the affected action proceeds. This is illustrative ownership, not an approved signature. First agree whether the minimal reply supplies context, modifies input or controls permission; these are different effects and must not all be included by assumption. Adding context does not itself guarantee that an already-planned tool call is replanned. No human approval is required for an automated code callback.

Alternatives and estimated effort:
- Defer all hook design: least MVP work; later add request/response models, callback wiring and tests. Existing observation events can remain, but assumptions about adapter inputs/capabilities may need revision.
- Design one contract now plus fake verification in M2 (recommended): small-to-medium extra design and moderate fake/testing work. Reveals waiting, response, failure and capability requirements early without adding real adapters.
- Implement full Claude/Codex hook support now: largest and most uncertain scope; requires real adapters, supported-version choices, response mapping, native timeout/error semantics and integration evidence. Conflicts with current native-integration deferral unless explicitly amended.

Minimum new design work: one request/reply shape and optional callback placement; supported-capability behavior; wait/timeout/cancellation/failure contract; ownership/order relative to observation callbacks. Avoid routing a blocking hook behind observation delivery that itself waits on the runtime, creating a dependency cycle. Prefer SDK facilities for native waiting and execution; do not recreate the native tool loop or implement a general shell-script runner. An unsupported required hook should fail before execution rather than silently degrade to an observation (recommendation awaiting approval).

Fresh primary-source evidence, inspected 2026-11-16:
- Claude Agent SDK hooks documentation: https://code.claude.com/docs/en/agent-sdk/hooks describes native callback registration and typed outputs for decisions, input modification and context. Python async callbacks can participate in this request/response path. Background hook execution is a different mode and is not the proposed blocking contract.
- Official Python SDK types: https://github.com/anthropics/claude-agent-sdk-python/blob/main/src/claude_agent_sdk/types.py includes PreToolUseHookSpecificOutput.additionalContext and updatedInput. This is source evidence, not a pinned-version runtime test.
- Codex app-server documentation: https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md documents server-initiated approval requests with responses; this does not establish a general equivalent of Claude PreToolUse context injection. Full parity has not been verified.

No SDK was run, dependency selected or new hook behavior approved. Q06 remains Open and BC04 Pending. Current accepted D26/D49 event callback and all failure policies remain unchanged. Next review should settle whether to adopt BC04 and the narrow first use case before choosing new interfaces or implementation details.

## Product target and replaceable execution — revision 28

D50 — **Approved requirement:** Sharon prioritizes avoiding strong coupling and a large future rewrite when execution gains capabilities or becomes a separately deployed service. Microservice extraction is a future possibility, not an instruction to build a service now. Continue the small MVP; do not promise zero refactoring, universal SDK parity or a stable network protocol merely from Python ABCs.

D51 — **Approved product acceptance target:** the first useful product must support a coder/reviewer workflow. The coder receives an implementation plan in Markdown and the necessary scoped permissions to edit/create/delete files and implement code/tests. The reviewer receives the design/test plan and produced work and checks coverage/conformance. Workflow code determines the next action; an extra decision agent is only a possibility. Precise permission fields, review output schema, test-execution policy and retry behavior remain to be designed. This refines the product goal beyond a demonstration, not the accepted Stage 04 native-integration boundary.

Stage 04 supplies contracts/harness/fake/standalone demo/workflow integration; native adapters and real roles are still later work. The product target is achieved only after real integration is verified. Coder and reviewer must refer to the same produced workspace/artifact revision. Reviewer write restrictions and whether it executes tests need explicit design; a read-only instruction alone is not enforcement. No new context model or logging dependency is introduced.

The event stream alone is not the entire execution API. Current handle_event returns None and D49 serializes local callback consumption; neither guarantees a pause before the next native model call. The runtime owns its internal loop. A hook reply can affect execution only through a supported native control boundary and adapter response mapping. Current contracts have no selected graceful stop/interrupt API; fail-fast exceptions are not a designed substitute for user-requested cancellation.

## P14 — reference-led boundary review (Proposed, 2026-11-16)

Scope: documentation and small published interface examples only, no deep code scan or live SDK tests. These references are relevant examples, not a verified ranking of adoption. No dependency, copied code or new ABC selected.

Primary documentation inspected:
- Vercel architecture: https://github.com/vercel/ai/blob/main/architecture/harness-abstraction.md separates a versioned harness specification, native translation, stream/control surfaces and session lifecycle. Documents host-driven and bridge-backed runtime placement. Current page assigns supplied sandbox ownership to the caller; earlier snapshot wording assigning general sandbox lifecycle to HarnessAgent must not be treated as current. Harness packages remain experimental per https://github.com/vercel/ai/blob/main/content/docs/03-ai-sdk-harnesses/01-overview.mdx.
- Triad provider design: https://github.com/Triad-Labs-Inc/harness-sdk/blob/main/docs/provider-adapters.md documents startTurn events separately from optional steer/interrupt/respondToPermission/respondToInput; a native callback can remain pending while a correlated application response is mapped back. Includes capability reporting and shared adapter tests. Its interface example is explicitly subject to finalization, not proof of complete implemented parity.
- AgentDock: https://docs.agdc.dev/developer/agent-adapters assigns launch, event mapping, interaction responses and stop/resume to the adapter. https://docs.agdc.dev/developer/ipc separates request/response from subscriptions. Its provider-specific capability limitations describe its chosen transport, not every possible native Codex surface. Architecture reference only; prior license caution remains, no reuse authorized.

Recommendation: retain events for observations; add only concretely needed typed request/response hooks and an explicit cancellation control rather than making every event return a generic command. Handler code may request cancellation through that control without importing a native SDK; registration and signature remain open. A cancellation request is cooperative and is not a guarantee of immediate process termination or rollback. Keep hook replies small but meaningful (for example an optional additional_context field if context injection is selected), rather than an opaque number/string with unspecified semantics. Correlation IDs become necessary when responses cross a transport or multiple requests can be pending. No specific shape or fourth ABC approved.

To reduce future rewrite risk: keep native types and SDK imports inside adapters; keep requests/events/results/hook payloads representable as data; keep role decisions outside provider code; use explicit capabilities and shared behavioral tests. Callable injection is a local API convenience, not a serializable wire value. A remote transport would exchange correlated messages and call the role locally or deploy it with execution; do not try to send Python callbacks or exception objects over an API. Workspace/artifact access, authentication, network interruption, error envelopes and reconnect/cancel semantics remain real future work. Define transport-facing version/compatibility policy when designing that transport; adding optional fields locally alone does not guarantee wire compatibility.

Small MVP proposal: task plus plan/design/test artifacts, a workspace and scoped native-enforced permissions, observable progress, explicit result/error behavior, coder-produced changes/tests and reviewer findings/verdict. Workflow routes on the role result, not incidental text events. Prefer a small validated review-result object for reliable routing; this is proposed and does not amend the accepted ExecutionResult fields. Advanced hooks are not inherently required to pass this basic workflow when all needed instructions are supplied before execution. Validate one concrete hook separately if BC04 is accepted, rather than building a full hooks framework before a real coder/reviewer run.

M1 impact is modest boundary/schema design plus contract tests later; optional hooks/cancellation add genuine failure/timeout work. No need to replace the five observation events or build HTTP now. P13/BC04 remains Pending; the user has requested this evaluation, not locked a new contract. Next recommendation: agree the minimal coder-to-reviewer input/output scenario, then select only the controls it requires.

## Maintenance rule

Read the stage specification, this board and the active milestone board before progressing detailed design. Record milestone-only choices on the milestone board. Record shared choices here with their status and evidence, link from affected milestone boards and update the stage specification for accepted changes. Detect conflicts before edits. Tell Sharon before changing any agreement; retain superseded entries and rationale. Keep revision entries in the stage board and specification matched for stage-level changes. A milestone-only entry needs no stage revision. The original saved files retain the historical record. Boundary changes must first be proposed in [milestone-plan.md](milestone-plan.md), then applied under D32 across all affected records. Do not turn a recommendation into “Approved” because it appears in a file.

## Scope and methodology checkpoint

2026-11-21 · D52 · **Approved PR scope.** Sharon directed PR #45 to carry only `designs/stages/04-agent-execution/` and to take main as-is elsewhere. The previous approach included project-wide discovery, progress and Atlas updates. Main now has newer shared records and Sharon may revisit discovery separately. See the [original PR comparison](https://github.com/SharonLanger/agent-playbook/compare/fefe4cc1065642b710a018ecb1088ececde852db...3d1e9e968b4ebd25ca0e641797dd6b1c21cc6fe0).

- **Goal and status.** D40 approves the four milestone outcomes and BC03 gates. The [stage README](README.md#canonical-milestone-and-readiness-index) tracks approval, verification, acceptance and merge. Sharon has paused M1 detailed design.
- **Consistency.** D42–D49 settle lifecycle ownership, callback order and the recorded exception policies. Older entries listing these as open describe earlier revisions. P13/BC04 and P14 remain proposals.
- **Research.** The [research notes](research/README.md) document interface examples. Native SDK selection and verification of provider parity belong to Stage 05.
- **Dependencies and guarded authorities.** The merged context and workflow contracts are available for M4 compatibility review. C01/Q12 still requires explicit reconciliation of execution-event ownership and role placement with [architecture](../../architecture.md) and [project structure](../../project-structure.md) before implementation lock.
- **Open choices.** The M1 discussion may address request/settings/permission fields, validation, missing evidence and concrete cleanup diagnostics. Hook responses, cancellation controls and a service transport have no implementation approval.
- **Outcome.** M1 can be drafted with those choices open when Sharon resumes the discussion. The detailed contract, test cases and implementation plan will need their own approval.

## Shared navigation exception

2026-11-21 · D53 · **Approved.** Sharon approved adding Stage 04 navigation to the design index, exploration index, Atlas guide and Atlas catalog. Readers can find the active design from the existing project entry points. D52 continues to govern the rest of the repository. Write the entries against current main. Sharon will regenerate the Atlas HTML. Project-wide progress is reserved for a later discussion.

## M1 alignment checkpoint — 2026-11-25

Sharon resumes detailed M1 design in [PR #72](https://github.com/SharonLanger/agent-playbook/pull/72), targeting PR #45's stage branch. This supersedes the earlier pause as current status; it does not authorize implementation or merging either PR.

- Main is `d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7`; PR #45 is draft/open at `b9d912fa5a8e984885d1808147cdb10297575ed5`; PR #72 starts this iteration at `bf3091b042409f6cd70c9ec42938873c9c66276a`. Main is an ancestor of both design branches. The repository instructions and guarded authorities already read remain unchanged.
- The complete specification, decision board, milestone boundaries, relevant history/research and all five M1 drafts were reviewed. D42–D49 answer earlier lifecycle/order/failure questions; dated earlier open statements remain history. M1 has draft documents, not a locked contract.
- Prior research is design evidence only; no new SDK/version, dependency or provider parity finding is claimed. M1 remains standalone; harness/fake implementation is M2, DemoAgent M3, CrewAI integration M4 and native integration Stage 05.
- C01/Q12 still requires explicit logical amendments to architecture and project structure before their approved meaning changes. Neither file changes in this iteration. Hooks/BC04 and P14 controls remain proposals.
- Remaining choices include exact request/settings/permissions, data constraints and identity/result semantics, validation diagnostic details, nested mutation, serialization and concrete cleanup diagnostics. D54 closes validation timing/propagation only.
- Outcome: continue M1 design one choice at a time. D54 fits the existing meaningful-boundary-validation scope; no milestone boundary delta is needed. Design/test/plan approval at an exact candidate commit remains pending.

## Construction-time schema validation — revision 31

D54 — **Approved:** M1 data models validate their schema during construction. Perform all agreed validation that can be determined from the supplied object data at creation, including nested values and any agreed cross-field constraints. An invalid object must not be successfully returned. A creation-time validation error propagates to the caller; do not swallow it, return a substitute object, or silently coerce invalid values into valid ones.

Evidence: Sharon selects construction-time schema validation, explicitly requires propagation of the error from object creation, and asks for all validations possible at creation. This accepts the preceding construction-time/no-silent-conversion recommendation. It does not approve every still-open field constraint or a particular exception class/library.

Alternative retained: explicit validators called only at execution boundaries would keep constructors simpler but rely on every caller remembering to validate. Construction-time validation establishes the same data contract for standalone callers, future adapters and test fixtures. Frozen event/result dataclasses remain selected under D37; no replacement library is selected.

Scope: validate the object's own agreed schema, not facts requiring execution, external state or provider capability evidence. Real tool permission enforcement, provider compatibility and execution-wide sequencing cannot be established by constructing a data object. Existing D16–D18 permissions distinctions, D17's exclusion of a tool/policy contradiction engine, D38's no-guessed-pairing rule and D42–D49 execution failure rules remain intact. An object created inside a later handler/adapter may raise into those existing failure paths; M1 implements no harness.

Q08 is answered for validation timing, coverage of locally checkable agreed constraints and creation-error propagation. Exact exception types/messages, validation rules for undecided fields and nested-copy/immutability policy remain open. Constructor validation alone is not a deep-immutability guarantee. [M1 design](m1-contracts-models/design.md#construction-time-validation--approved-d54), M1-T05/T08/T09 and implementation step 3 carry this decision together.

Documentation impact: stage-local design/status records only; no runtime, supported command/configuration or public-guide change. Atlas navigation/status remains “design in progress”; no catalog/view change is needed. D53's HTML ownership remains unchanged. No application tests or native checks are claimed for this documentation update.

## Standard validation exceptions — revision 32

D55 — **Approved:** use standard Python `TypeError` for a wrong supplied type and `ValueError` for a correctly typed value that violates an agreed value constraint. Validation messages identify the model, field and violated rule. Creation errors propagate under D54; no custom `SchemaValidationError` or exception hierarchy is introduced.

Evidence: Sharon says “I like your suggestion” in response to the standard-exception recommendation and its diagnostic proposal. Alternative retained: a dedicated validation exception would allow callers to distinguish model validation from unrelated programming failures with one catch type; standard exceptions were selected for simplicity and familiar meaning. Callers cannot identify all model-validation failures solely by catching these broad built-in types.

Q08 is now answered for exception classes and required diagnostic content. Exact field constraints, diagnostic formatting, multiple-error reporting and nested-data mutation remain open. Do not infer constraints from this exception choice. D54's construction timing/no coercion, D37 dataclasses and D42–D49 propagation/cleanup remain unchanged. This stays within M1; no boundary amendment or guarded architecture/structure change is required.

The M1 design, M1-T05/T08/T09 and implementation steps 3–4 are updated together. Main/base and governing documents retain the prior checked revision; #72 was checked at `0555e3fad1a4c8ce36cea7226714706ffb8b06b1`, and #45 remains draft/open at `b9d912fa5a8e984885d1808147cdb10297575ed5`. The complete detailed package remains unapproved; no implementation or merge is authorized.

## Immutable event snapshots and future hooks — revision 33

D56 — **Approved:** event instances are immutable snapshots after construction, including nested JSON data. The original dictionaries/lists retained by a producer must not be able to alter the constructed event; consumers must not be able to mutate nested event data through its supported API. D37's frozen dataclasses remain selected, strengthened by this nested-data guarantee. Exact immutable container representation, helper placement and JSON conversion API remain detailed-design choices; no library is selected.

Evidence: Sharon first selected immutability and requested an effort/risk assessment, then asked that future event enhancements and hooks adding context remain possible. After the explanation distinguishing immutable instances from schema evolution and hook responses, he confirmed “I go with your recomandation”.

Alternatives retained: mutable payloads are simpler but can invalidate a validated event; defensive copying alone prevents mutation through producer aliases but still permits consumers to alter the event's own nested data. Deep immutability was selected to keep observations consistent across consumers. The qualitative effort assessment was small-to-moderate: recursive validation/snapshot construction and meaningful mutation tests, with representation/JSON-conversion and payload-copy cost as the main risks. This is an estimate, not a measured implementation result or an approved generic immutable-object framework.

**Extensibility clarification:** an immutable instance cannot acquire or change fields after construction. A later explicitly reviewed schema revision can add fields and construct new instances. Future execution-affecting hooks may use separate request/response data: a handler can prepare additional context locally and return it in a new response for an adapter to translate through a supported native control point. Immutable events do not prohibit that feature. This preserves the extension direction; it does not select a hook schema, guarantee a particular provider hook, change the current None-returning EventHandler, or approve BC04/P13/P14 implementation. BC04 remains Pending; any actual hook scope change must use the milestone-plan process first.

D54 validation/no silent coercion and D55 constructor exceptions remain in force. Snapshot representation may preserve accepted JSON meaning using immutable containers; it must not repair invalid data by coercion. Mutation-attempt exception details remain to be specified with the representation. M1-T10/T11 and implementation steps 3–4 cover the snapshot guarantee without implementing a stream, hook or provider. Q08 is answered for event nested-mutation policy; representation/serialization and policies for other unselected models remain open.

This is within M1's existing event-data boundary. No milestone scope delta, guarded architecture/structure edit, runtime change or merge is authorized. Current #72 parent is `13fb6241de20d980c2c46dc02be0a68135b19221`; #45 remains unchanged. Prior governing records are reused at the same revisions. Documentation/public-guide/Atlas impact remains stage-local design status only; no executable validation result is claimed.

## Revision history

| Revision | Date | Change |
|---|---|---|
| 1 | 2026-11-14 | Created recoverable decisions, alternatives, open/answered questions, conflict register and research actions. |
| 2 | 2026-11-14 | Added verified native/reference findings, source snapshots and P01–P06; answered Q14–Q16, completed A02/A03. All new design choices remain Proposed. |
| 3 | 2026-11-14 | Recorded D09–D13 and MVP correction; resolved C03, preserved superseded arrangements, clarified text/ABC behavior, proposed P07 and tracked permissions/logging/native-integration limits. |
| 4 | 2026-11-14 | Added D14/D15 acceptance, answered Q19/Q23, clarified native permission enforcement and tool availability versus auto-approval; no runtime implementation. |
| 5 | 2026-11-14 | Recorded autonomous MVP scope, deferred human approval and no separate tool/policy contradiction engine; native-denial outcome policy remains open. |
| 6 | 2026-11-14 | Clarified tool-setting intent (D18), ecosystem-first incremental design (D19), and proposed P08 phased plan/call flow; no implementation. |
| 7 | 2026-11-14 | Accepted design sequence/settings simplicity (D20/D21); added P09 harness explanation and proposed adapter selection, with scope/lifetime open. |
| 8 | 2026-11-14 | Accepted execution wiring/adapter-selection direction (D22); moved to design step 2 and drafted P10 minimal contracts with request/result responsibilities and unresolved semantics clearly marked. |
| 9 | 2026-11-14 | Reaffirmed separate one-method contracts (D23), clarified the schema location, and retained EventHandler ABC versus callable as a targeted open question (Q32). |
| 10 | 2026-11-14 | Recorded mandatory explicit role handle_event implementations (D24), clarified mapper versus handler ownership, and proposed P11 Agent ABC plus callback wiring. |
| 11 | 2026-11-14 | Accepted the Agent ABC and role-side handle_event contract (D25), answered Q32, updated the desired tree, and corrected the earlier misplaced provider/role pushback. Future permission/system methods remain open. |
| 12 | 2026-11-14 | Recorded explicit approval of all three ABCs and minimal declarations (D26); reviewed both records and current canonical boundaries, corrected stale statuses, and logged remaining design gaps without adopting new policies. |
| 13 | 2026-11-14 | Recorded D27–D32 and Q35–Q38; answered Q20; preserved original records; authorized draft design PR and introduced explicit plan-first milestone boundaries without changing roadmap or implementation. |
| 14 | 2026-11-14 | Added D33 merge-last rule and D34 five-event approval; partially answered Q01, clarified P01 remaining proposals and payload placement; no runtime changes. |
| 15 | 2026-11-14 | D35 records reference-led direction and future-category endorsement; P12 proposes reviewer-grounded fields with fresh source references; no field approval or implementation. |
| 16 | 2026-11-14 | D36 accepts fields, renames tool_call_id, retains output; separates missing identity from unknown outcome; class notation remains illustrative. |
| 17 | 2026-11-15 | D37 approves frozen dataclasses, enum statuses and role match dispatch; D38 forbids guessed pairing; reviewer example and M1 readiness recorded. |
| 18 | 2026-11-15 | D39 records dependency-gated parallel work; BC03 proposes M1–M3 standalone/M4 integration gates; current context and roadmap evidence recorded without adoption of AgentContext. |
| 19 | 2026-11-15 | D40 accepts boundaries/gates; D41 defers dependent detail; main governance integrated and current milestone readiness recorded. |
| 20 | 2026-11-15 | D42 records lifecycle ownership, callback alternative and extensible empty start payload; callback/error guarantees remain open. |
| 21 | 2026-11-15 | D43 accepts fail-fast handler errors; D44 defers per-agent configuration/injected error behavior; terminal delivery and remaining failure semantics stay open. |
| 22 | 2026-11-15 | D45 accepts skipping terminal notification after handler failure; cleanup remains independent and original failure propagates. |
| 23 | 2026-11-15 | D46 accepts adapter exception propagation and distinguishes returned unsuccessful runtime outcomes; remaining terminal/cleanup policies stay open. |
| 24 | 2026-11-15 | D47 skips terminal notification on adapter exceptions even with a healthy handler; result-return delivery remains unchanged. |
| 25 | 2026-11-15 | D48 preserves the original exception and cleanup diagnostics; a sole cleanup exception propagates normally. |
| 26 | 2026-11-15 | D49 accepts sequential awaited callbacks per execution; clarifies existing async contract and records dual-mode support as unselected. |
| 27 | 2026-11-16 | P13/BC04 evaluate native blocking hooks versus observations; no scope or contract approval. |
| 28 | 2026-11-16 | D50/D51 record replaceability and real coder/reviewer product acceptance; P14 compares reference contracts without changing stage scope. |
| 29 | 2026-11-21 | D52 records Stage 04-only PR scope and the methodology reconciliation. Product decisions and milestone boundaries retain their existing approvals. |
| 30 | 2026-11-21 | D53 authorizes four shared navigation files. Stage requirements and milestone approvals retain their existing status. |
| 31 | 2026-11-25 | D54 approves construction-time schema validation and propagated creation errors; resumes M1 design in #72 with synchronized design/test/plan and unchanged milestone boundaries. |
| 32 | 2026-11-25 | D55 approves standard TypeError/ValueError validation exceptions and model/field/rule diagnostics; matching M1 design/test/plan updated. |
| 33 | 2026-11-25 | D56 approves immutable event snapshots including nested data and preserves schema evolution/future hook responses; BC04 stays Pending. |
| 34 | 2026-11-26 | D57 consolidates inherited M1 approvals and newer D54–D56, reconciles stale current question summaries, and separates residual choices from design-package preparation. No behavior or scope change. |
| 35 | 2026-12-01 | D58–D62 record invocation settings, model/effort mapping, unattended scoped permissions, data representation and failure semantics. Field-level gaps and native acceptance are explicit. |
| 36 | 2026-12-02 | D63 selects portable tool IDs and one required resolver before each agent starts. Whole-workflow checks and version constraints are deferred. |
| 37 | 2026-12-02 | D64 locks the frozen ToolRequest shared by tool settings and adapter resolution. |
| 38 | 2026-12-02 | D65 defines nonblank, verbatim event identifiers and assigns validation to event construction. |
| 39 | 2026-12-02 | D66 selects dict/list input for event payloads. The provider mapper converts native tuples. |
| 40 | 2026-12-02 | D67 sets recursive working-directory reads for omitted read_file values and zero paths for an empty tuple. |
| 41 | 2026-12-02 | Record Claude's file tools as the design reference and Claude-first as the preferred native adapter order. |
| 42 | 2026-12-03 | D68 applies one recursive path rule to read, write and edit in availability and preapproval. Empty values now select the working directory. Corrected the earlier interpretation of adapter order. |
| 43 | 2026-12-03 | D69 records the shared denial entry and Claude’s documented native allow/deny support and edit/write limitation. |
| 44 | 2026-12-03 | D70 accepts a shared path policy for edit and write in the MVP. The agent author chooses tools and scopes. |
| 45 | 2026-12-03 | D71 applies the recursive working-directory default to a file tool in the denial list. An empty outer list adds zero denials. |
| 46 | 2026-12-03 | D72 selects a typed, adapter-owned tool binding. D73 selects one ToolResolutionError for unsupported tools or scopes. Passing the binding into the invocation remains open. |
| 47 | 2026-12-03 | D74 adds the required keyword-only `resolved_tools` argument to adapter `run`. Each invocation receives the bindings its adapter prepared. |
| 48 | 2026-12-03 | D75 supersedes D74. Each adapter prepares tools inside `run(request, *, on_event)` before starting the native session. |
| 49 | 2026-12-03 | D76 keeps model tier and effort translation inside adapter `run`. The M1 adapter ABC needs no separate model resolver. |
| 50 | 2026-12-03 | D77 gives `write_file` Claude-style whole-file semantics for both creation and replacement. Deletion remains open. |
| 51 | 2026-12-03 | D78 defers portable file deletion to Stage 05 and preserves D51’s coder requirement. |
| 52 | 2026-12-03 | Recorded M1 acceptance, the #73 merge on main and the guarded ownership and placement amendments from #72. |
| 53 | 2026-12-03 | Reconciled current guidance with the accepted M1 package and merged #73. Registered the approval, distinguished settled contracts from M2 and Stage 05 evidence, and refreshed the stage index. |
| 54 | 2026-12-04 | D79 settles the fake’s configurable call count and repeatable mapped pairs. Q36 retains the script-content choices. |
| 55 | 2026-12-04 | D80 gives the scenario ownership of simulated tool selection and order. D79 supplies the count and M1 supplies the request policy. |
| 56 | 2026-12-04 | Applied the merged milestone decision workflow to M2. Its board owns D79/D80 and their original approvals. Shared execution contracts and milestone boundaries retain their existing scope. |
| 57 | 2026-12-11 | Recorded M2 package approval, implementation acceptance in #76 and readiness for the standalone M3 design. The M2 board owns its decisions and the milestone index links the evidence. |
| 58 | 2026-12-14 | Recorded M3 acceptance and the #78 merge. M4 can use the accepted agent for its workflow compatibility review. |
