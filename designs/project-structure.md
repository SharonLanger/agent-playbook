# Project structure

Status: **GUARDED.** Existing protection is retained; follow the design contract.

Status: **Approved structure / guarded baseline**. Approved by Sharon before the
pre-Stage 01 refactor. This file governs folder ownership; the target architecture
continues to govern behavior. Future component folders are reserved, not implemented.

## Change rules

Read this file before placing or moving code. Changes to the directory boundaries,
responsibilities, or dependency rules require explaining the logical additions/removals and consequences for each affected guarded file
and obtaining Sharon’s explicit approval before editing; keep an inspectable diff. Ordinary files added within an
existing boundary do not require a new structural approval. Never hide new behavior
inside a folder-only refactor. Keep imports, CLI entry points, PyCharm configurations,
checks, packaging, tests and documentation aligned when a path changes.

This is the current layout authority. The layout in the locked Stage 00 architecture
is historical; it does not override this explicitly approved refactor. Its historical
approval wording and CrewAI acceptance discrepancy are tracked in progress.md.

## Repository and application

| Path | Responsibility |
|---|---|
| `designs/` | Architecture, guarded structure, stage plans and learning records |
| `designs/diagrams/` | Diagram sources, static/animated SVG and viewer |
| `.github/workflows/` | Hosted PR automation; the PR quality workflow invokes maintained local tooling |
| `CHANGELOG.md` | Maintainer version history and merged PR numbers/titles between recorded main cutoffs |
| `.run/` | Shared portable PyCharm tasks |
| `app/pyproject.toml`, `app/uv.lock` | Package metadata, dependency pins and check configuration |
| `app/application.yaml`, `app/application.local.yaml` | Shared external runtime YAML and ignored machine overrides; user guide in `app/docs/configuration.md` |
| `app/src/agent_playbook/` | Installed runtime Python package |
| `app/tooling/` | Bootstrap, quality checks, version changes, release build and verification |
| `app/examples/` | Sharon’s personal sandbox; no unrequested access/maintenance; excluded from the maintained application boundary |
| `app/examples/workflows/` | Personal sandbox contents; not catalogued, inspected or maintained by agents without a specific request |
| `app/tests/` | Maintained application/tooling tests with independent fixtures; no dependency on personal examples |
| `app/docs/` | Maintained official product documentation; update affected guides/indexes in the same PR; no internal/temporary material |
| `app/dist/` | Generated local releases; ignored by Git |
| `sandbox/` | Curated historical references and draft ideas, outside the application and its governing design |

`src` is a packaging boundary. Put application code inside `agent_playbook`,
then inside its owning component. Keep only package entry points and build metadata
at the package root. Tooling is also code, but it is developer code and is not shipped
in the application Wheel. Deployment/CI helpers belong under tooling when introduced;
this refactor creates neither deployment infrastructure nor CI.

## Runtime components

All paths below are relative to `app/src/agent_playbook/`.

| Folder | Ownership | Current contents |
|---|---|---|
| `cli/` | Parse arguments, display outcomes, delegate commands | `parser.py` owns arguments; `commands.py` owns dispatch and presentation; checkout-tooling bridge |
| `application/` | Prepare and execute the selected application run | `assembly.py` loads settings before framework imports; `workflow_registry.py` maps implementation keys to classes; `workflow_factory.py` validates a selected YAML entry and constructs a fresh wrapper; `workflow_runner.py` calls the ABC lifecycle; `results.py` owns typed outcomes |
| `releases/` | Discover and launch completed local releases | `discovery.py` finds a compatible installation; `launcher.py` launches the selected interpreter; CLI owns messages; build logic stays in tooling |
| `config/` | Runtime settings and validation | YAML loader with duplicate-key checks, shared validation, raw workflow catalog, file selection and CrewAI startup mapping |
| `workflows/` | Shared ABC/lifecycle/errors and named packages with `workflow.py`, `flow.py`, `state.py`, `steps.py` | Stage 01 CrewAI flows with application-facing wrappers |
| `agents/` | Application agent roles and the `Agent` ABC in `agent.py` | `agent.py`, implemented in S04.M1 |
| `execution/` | Shared execution contracts, events, request, result, settings and permissions | Shared contracts and typed models implemented in S04.M1 |
| `execution/adapters/` | Concrete execution adapters and their native message mappers | Responsibility note; deterministic fake planned for M2 and native integrations for Stage 05 |
| `observability/` | Native tracing integration; future event/logging contracts deferred | Langfuse adapter and responsibility note |
| `observability/adapters/` | Concrete provider setup and delivery, including native Langfuse | Langfuse connection, explicit mock writer and runtime setup/flush |

Under `execution/contracts/`, `execution_adapter.py` owns the adapter ABC, `event_mapper.py` owns the mapper ABC and `event_handler.py` owns the typed async callback. Under `execution/`, `events.py`, `request.py` and `result.py` own the shared data. `settings.py` aggregates the four groups in `model_settings.py`, `system_settings.py`, `tool_settings.py` and `permissions.py`.

M2 places the harness in `execution/harness.py` and the fake under `execution/adapters/`. M3 places the standalone demo role under `agents/demo/`. M4 integrates execution into CrewAI workflows. Stage 05 puts each native adapter and mapper under `execution/adapters/<provider>/`.

Create named workflows and provider subfolders as their stages introduce them.
Do not create speculative classes or empty implementations. Keep each workflow's
state and steps with that workflow rather than in global `models` or `utils` folders.

## Dependency rules

- CLI delegates execution to the workflow runner or release discovery/launcher; it owns no workflow logic.
- The workflow runner calls assembly before the registry imports concrete wrappers. Assembly owns
  integration setup; the registry owns stable class keys; the factory validates only the selected YAML entry and constructs a fresh wrapper. The ABC owns lifecycle transitions; the runner owns call order and outer result/error handling. CrewAI retains step orchestration.
- Release discovery does not start a process; the launcher does not select a release or print messages.
  Neither module imports the application runner. Launching a release crosses an interpreter boundary.
- Workflows own routing and state. Application roles consume shared execution data. Execution calls the supplied handler and remains independent of concrete roles. Provider clients and native message types stay inside execution adapters. Observability owns telemetry integration and export.
- Native Langfuse instrumentation may be imported at the reviewed application runner (scope/propagation), assembly (initialization) and CLI cleanup boundaries. `observability/adapters/langfuse/runtime.py` owns concrete initialization/flush functions; configuration and client creation remain in the adapter. Context and workflow business steps stay provider-free. No broker or generic tracing facade is required. Agent execution adapter isolation is unchanged.
- Runtime modules must not import checkout-only tooling or learning examples.
- The CLI's development bridge may invoke checks, version and release scripts in `app/tooling/` as subprocesses
  only in a development checkout. Installed releases reject all developer commands clearly.
- Tooling may invoke the application CLI. Building a release and selecting a release
  are separate responsibilities.

```mermaid
flowchart TD
    CLI[CLI] --> APP[Application assembly and runner]
    CLI --> REL[Release discovery and launcher]
    CLI -. Development checkout .-> TOOLS[Tooling subprocess]
    APP --> WF[Workflows]
    APP --> CFG[Runtime configuration]
    WF --> EXEC[Execution contracts]
    EXEC --> SDK[SDK adapters]
    APP --> OBS[Observability]
    OBS --> EXPORT[Export adapters]
```

The graph shows the workflow and integration boundaries. Stage 04 M1 supplies the shared agent contracts. The harness, workflow integration and native execution adapters follow the milestone order above.

## Compatibility and validation

Preserve `agent-playbook` and `python -m agent_playbook.cli`, including `run`,
`run --version`, `dev-run`, `version`, `test`, and `check`. Preserve the direct
`python -m agent_playbook` entry point. Update shared Setup/Release paths to tooling.
Tests mirror runtime component folders and separately cover tooling. The maintained target excludes the personal examples sandbox; track implementation of exclusion separately from this ownership rule.
Validate the full local gate, clean bootstrap, wheel contents and isolated release
execution after structural moves. macOS PyCharm execution of changed paths requires local confirmation by Sharon.



## Permanent design ownership

| Path | Responsibility |
|---|---|
| `designs/AGENTS.md` | Mandatory design instructions, explicitly loaded from root instructions |
| `designs/architecture-walkthrough.md` | System-wide illustration of the target, beside the architecture it explains |
| `designs/governance/design-contract.md` | Guarded change/placement/maintenance contract |
| `designs/governance/guarded-files.md` | Minimum guarded-file register; existing protection is never silently removed |
| `designs/atlas/` | Permanent generated Current/Explorations viewer, catalog, builder, diagrams and viewing instructions |
| `designs/explorations/` | Indexed non-binding research, alternatives, POCs and unresolved discussions |
| `designs/refactors/<slug>/` | Independent workstream: README owns scope/status/next action; requirements and decisions are shared; research and learning exist when needed. A single package keeps design/test-cases/implementation-plan/reviews here without requiring M1. Historical records preserved by a refactor stay under its archive. |
| `designs/refactors/<slug>/m<number>-<outcome-slug>/` | Optional milestones when outcomes warrant them: README, design, test cases, implementation plan and reviews, with the same approvals and bounded review process as stages |
| `designs/stages/` | Permanent stage contracts, lessons and evidence |
| `designs/stages/<stage>/learning/` | Stage-specific explanations and exercises, within the owning stage |
| `designs/stages/<two-digit-number>-<slug>/` | Stage README with the canonical milestone/status table and next action, shared requirements and decisions, and stage learning or research as needed |
| `designs/stages/<stage>/m<number>-<outcome-slug>/` | Milestone README, design, test cases, implementation plan and its own review evidence |

Follow the [stage, refactor and milestone working method](governance/stage-milestone-workflow.md) for file contents, approvals and review. Existing stage/refactor layouts and named working packages retain their paths, stable IDs, history and guards. [Repository-wide progress](progress.md) owns the project roll-up.

Canonical Markdown and the navigation catalog supply the Atlas. The runtime component table above governs the approved Stage 04 paths. Explorations preserve alternative layouts and concrete role ideas.

## Accepted runtime structure

PR #34 was accepted and merged at `96cb1f8`. The current paths above include the application assembly/factory/runner split, release discovery/launcher split, extracted CLI parser and app-root YAML. Personal examples are excluded from default application tests, types, lint, formatting and release source inputs; explicit manual sandbox lint/format remains possible on request.

The earlier [runtime proposal](refactors/2026-11-12-runtime-structure/proposal.md) preserves optional role/harness/tool thinking; consult the exploration index before extending it. Those candidate paths are not approved implementation contracts. The temporary Verify Refactor task/helper are removed with Sharon's approval; standard application check/test commands remain the maintained verification entry points.

## M4.1 context placement (approved 2026-11-14)

`app/src/agent_playbook/context/models.py` owns frozen, data-only `ExecutionContext` and `ObservabilityContext`. It depends only on the standard library. Application runner/factory and workflows may import these types; the context package imports no application, workflow, execution adapter or telemetry SDK. The runner creates invocation identity after selection, the factory forwards it, and the Workflow ABC and concrete wrappers forward it into the selected CrewAI Flow. The context remains outside business state and provider clients.

## M4.2/M4.3 placement approval — 2026-11-15

Sharon explicitly approved the M4.2/M4.3 design, tests and plan at `ab3fab459c97eed44cc0b202402e559a827a71cf` and RUN-G01–08 in the implementation handoff on 2026-11-15. The narrow native tracing dependency exception above supersedes the exporter-only rule for these reviewed boundaries; no component moves or context API changes are authorized.

## LOG-G02 — application logging placement, 2026-11-16

Sharon approved `observability/logging.py` for thin context-based logging helpers and `observability/adapters/otel_logging/` for OTLP setup, explicit connection check and scoped cleanup. Existing config models/loader own enabled, level and endpoint settings. Assembly configures the integration and the runner owns one logging lifetime per CLI run, preserving its existing context identity. ExecutionContext remains data-only and never stores a logger, provider or client. No new generalized broker or startup registry is introduced.
