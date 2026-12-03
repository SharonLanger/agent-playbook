# Approved Target Architecture

Status: **GUARDED.** The approved component boundaries below remain in force. [Current implementation](progress.md) and [optional explorations](explorations/README.md) are separate records. [Open the permanent Atlas](atlas/README.md).

Revision: 2026-11-11 · Scope: the completed Agent Playbook application.

Agent Playbook is a reusable Python environment for defining, executing, observing
and testing workflows. A developer selects a workflow and supplies typed input.
The application prepares the run; CrewAI Flows coordinates its steps; Python logic
and agent SDK adapters perform the work; Langfuse exposes correlated execution traces.

[Open the diagram collection](diagrams/README.md) · [Walk through a run](architecture-walkthrough.md)

## System structure

![Target components and integration boundaries](diagrams/01-system.svg)

[Animated version](diagrams/01-system.animated.svg)

These are logical responsibilities. They do not imply separate network services.
The core is a local Python application. SDK adapters may use the runtime/process
boundary required by their SDK; this diagram does not assume both SDKs are native
Python libraries. Langfuse is accessed through its configurable integration.

| Component | Owns | Receives → produces |
|---|---|---|
| CLI / PyCharm entry point | User invocation and presentation | Workflow choice + input → output and exit status |
| Application runner | Configuration assembly, selected workflow construction and overall outcome | Run request + configuration → validated native result and serialized presentation |
| Workflow contract and definition | ABC lifecycle guards, typed input/output validation and serialization; CrewAI steps and branches | Selected input + CrewAI result → validated outcome and display text |
| CrewAI Flows | Execution of transitions and workflow state | Workflow definition + input → workflow outcome |
| Python step | Deterministic application logic | Typed step input → typed result or error |
| Application agent role | Role behavior and consumption of typed execution events | Shared event → role handler |
| Agent execution contract | Provider-independent request, callback and result semantics | Task + execution settings + typed callback → execution events, result or failure and applicable correlation metadata |
| Claude / Codex adapters | SDK-specific invocation, native session handling and native message mapping | Execution request → native run → shared content/tool events and outcome |
| Deterministic executor | Controlled behavior for workflow regression tests | Fixture request → prescribed success or failure |
| Observability boundary | Native tracing setup and selected application correlation; future event/logging contracts remain deferred | Execution scopes → native observations |
| Langfuse adapter | Native client setup and delivery policy | Configured endpoint/credentials + native SDK/instrumentor → traces/spans |

The runner selects a configured class through the registry and calls its final ABC lifecycle methods. The workflow wrapper validates input and output; CrewAI executes the workflow's control flow.
A workflow can contain ordinary Python steps without invoking an agent.
Provider adapters become interchangeable only to the extent that they satisfy the
same contract; incompatible capabilities require an explicit contract decision.

## Execution and failure flow

![A workflow run with validation, step routing and failure handling](diagrams/02-execution.svg)

[Animated version](diagrams/02-execution.animated.svg)

1. The entry point supplies the workflow selection and input to the runner.
2. The runner validates input and required configuration, selects integrations,
   creates a run identity, and starts observation of that run.
3. CrewAI executes the workflow's first eligible step and passes it the required data.
4. A Python step computes a result. An agent step uses the shared harness, which delivers the local start event before invoking the selected execution adapter. The adapter starts the native session and maps messages from the provider-owned loop into shared content and tool events. It awaits the supplied callback for each event in order. On a normal adapter return the harness delivers the local finish event with the same result it returns to the caller.
5. The workflow validates the result, updates its state, and selects the next step,
   branch, completion condition, or failure route.
6. The runner returns the final outcome and run identity. An unrecovered failure
   is reported explicitly and produces a nonzero CLI exit status.

Parallel branches are part of workflow definitions where needed. Their join rules
and failure semantics must be explicit in the relevant workflow's design.

| Condition | Required behavior |
|---|---|
| Invalid input or missing required configuration | Reject the run with an actionable error before starting work |
| Invalid step output | Treat as a step failure; do not feed malformed data into another step |
| SDK execution error or timeout | A normal unsuccessful adapter outcome is an execution result. Unexpected adapter or handler exceptions and cancellation propagate through the harness. The workflow applies its failure policy at its boundary. |
| Retryable failure | Retry only within an explicit bound, accounting for SDK retries and side effects |
| Unrecoverable failure | At the workflow boundary, record and report failure through the existing workflow contract. An escaping exception in the inner harness produces no finish event. |
| Observation export failure | Make the telemetry problem visible; specify whether execution continues or stops before integration acceptance |

This design does not promise exactly-once execution, automatic crash recovery or
safe retries of side effects. Those guarantees require concrete persistence,
idempotency and SDK behavior decisions before they can be claimed.

## State, sessions and observation

![Correlating run, step and agent events into Langfuse traces](diagrams/03-observability.svg)

[Animated version](diagrams/03-observability.animated.svg)

| Information | Owner | Boundary |
|---|---|---|
| Run identity and overall outcome | Runner | Returned to the workflow caller and used to correlate telemetry at integration. The five standalone M1 role events require no workflow run ID. |
| Workflow state and step outputs | Workflow execution | Explicit inputs to subsequent steps |
| Agent session identity and SDK lifecycle | SDK adapter | Session references mapped to run/step identities |
| Shared role-facing execution events | Execution layer | The adapter maps provider evidence and the harness owns local lifecycle notifications. Roles consume these events with telemetry enabled or disabled. |
| Traces, logs, timing and diagnostic export | Observability integration | Inspection and diagnosis; not authoritative workflow state |
| Endpoints and provider selection | Configuration | Supplied at application assembly, outside workflow logic |
| Credentials | External secret configuration | Used by adapters; excluded from source control and telemetry |

A workflow run may involve multiple agent sessions. A session identifier alone is
not a workflow identifier. The event model connects a run, its steps and associated
agent executions without requiring workflow logic to import Langfuse-specific types.

Observation is not scheduling. Langfuse receives execution evidence; it does not
decide which workflow step runs next. Live workflow control, pausing and resuming
are not assumed capabilities of its UI.

## Configuration and replaceability

Configuration selects the workflow and integrations, supplies external endpoints,
and supplies credentials through environment-specific settings. The runner validates
required settings before execution. Secrets must not be copied into trace payloads.

Workflow code depends on narrow request/result contracts. Agent SDK clients remain inside their execution adapters. Native Langfuse scope/propagation is permitted at the reviewed application runner boundary, with setup and resource policy centralized in the Langfuse adapter. Changing a compatible implementation should change
assembly/configuration and the adapter, rather than every workflow step.

Exact request fields, SDK transport/language choices and provider capability checks
are specified when their integration is designed. A future REST API, queue service,
custom dashboard or additional orchestration framework is not required by this target.

## Verification and delivery

The same workflow definitions run against deterministic executors in regression tests.
Tests assert state transitions, routing, results and failure behavior. Live-provider
integration tests are explicit and separately configured.

The developer workflow is: one bootstrap → editable environment → named IDE/CLI tasks
→ local quality gate → versioned Wheel → hash verification → isolated installation.
Pyright, Ruff and pytest make up the local gate. The release records version, source
revision and SHA-256 evidence; a source-edit experiment verifies installation isolation.
Shared PyCharm task configurations are a completion requirement for Stage 00 (issue #24).

## Decisions to resolve at integration boundaries

The target fixes responsibilities and relationships. The relevant stage must settle:

- Whether workflow state needs durable checkpoints, and what resume guarantees mean.
- SDK cancellation, timeout, session reuse and capability differences.
- Retry budgets and idempotency rules for operations with side effects.
- Telemetry outage policy, redaction, payload limits and retention.

These open decisions must remain visible; they must not become implied guarantees
in diagrams or implementation. Proposed changes to agreed boundaries receive explicit
review. Implementation order is in [roadmap.md](roadmap.md); implemented behavior is
tracked in [progress.md](progress.md).


## Maintained views and exploratory boundaries

The Atlas projects implementation status and approved design. Explorations retains alternatives for concrete coder, reviewer and verifier roles and for future execution controls.

Agent execution owns the provider-independent requests, results and shared event types delivered to application roles. Native SDK types and concrete native message mapping stay inside execution adapters. The [Stage 04 execution specification](stages/04-agent-execution/specifications.md) defines the five-event contract and its milestone ownership. The [agent execution exploration](explorations/agent-execution/README.md) preserves the earlier alternatives.

Langfuse remains the approved initial tracing integration. Alternatives and application logging requirements are indexed in [observability exploration](explorations/observability.md). Traces and application logs have distinct purposes; their future storage/export choices are not decided by this Atlas update.

PR #34 is accepted and merged at 96cb1f8. Current runtime uses application/assembly.py for setup, workflow_factory.py for construction and workflow_runner.py for execution; releases/discovery.py selects installations and launcher.py starts their interpreter. Shared YAML is app/application.yaml. These implement existing application/release boundaries. The earlier [runtime proposal](refactors/2026-11-12-runtime-structure/proposal.md) remains useful historical reasoning; its detailed role/harness/tool paths are exploratory. Unsupported required provider capabilities must be reported explicitly; exact future contracts remain undecided.

Apply the [mandatory design contract](governance/design-contract.md) before adding responsibilities or changing these boundaries. Preserve all approved historical stage baselines and their protection.

The approved workflow-contract refactor is specified in [the five-file package](refactors/workflow-contract/README.md). It introduces in-memory per-attempt status, phase-specific failures and YAML-selected registry classes without moving step scheduling from CrewAI. Child workflows, recovery and context/Langfuse remain separate work.

## M4.1 execution identity amendment (approved 2026-11-14)

The application runner creates a data-only `ExecutionContext` for each selected invocation. It contains a stable application correlation ID and nested workflow/run identity. The existing factory, Workflow constructor and concrete wrapper pass the same reference to the CrewAI Flow. Derived agent identity preserves the parent correlation and workflow run without mutating the parent. The context is separate from CrewAI business state and its framework execution_context. M4.1 does not export telemetry or alter `RunResult`; the later tracing target and provider isolation remain in force.

## M4.2/M4.3 native tracing amendment (approved 2026-11-15)

Sharon explicitly approved the M4.2/M4.3 design, tests and plan at `ab3fab459c97eed44cc0b202402e559a827a71cf` and RUN-G01–08 in the implementation handoff on 2026-11-15. Native Langfuse scopes and attribute propagation replace a mandatory provider-neutral observation/exporter path for this phase. Assembly initializes one shared native provider and automatic OpenInference CrewAI wrappers before execution; the runner scope begins after selection/context creation and encloses construction through RunResult. CrewAI owns scheduling; no client/handle is stored in context or business state. Native scopes record escaping failures while existing application error types and causes remain. Short-lived CLI finally attempts flush after scopes close; cleanup faults cannot replace workflow results/errors. Python callers retain shared SDK resources rather than shutting them down per call. Configuration is process-scoped. Disabled mode installs no pipeline. Native input/output/exception capture is retained; settings/credentials must not be trace payloads. No arbitrary business-secret recognition is promised. Logging remains deferred.

## LOG-G01 — logging M2 follow-on, 2026-11-16

Sharon approved application logging using the existing immutable ExecutionContext. Application code calls thin context/message/optional-field level helpers. A dedicated standard Python logger and OpenTelemetry logging provider export directly to local VictoriaLogs; logging setup belongs to assembly and its lifetime to the runner. The exporter and SDK state stay outside context and workflow code. Operational logging and native Langfuse initialization/runtime/cleanup failures produce safe terminal warnings without changing workflow outcomes; malformed application configuration remains an error. No generic broker or change to native tracing capture is authorized. This dated addition supersedes the final sentence above only for M2 scope; Stage 02's prior approved history remains intact.
