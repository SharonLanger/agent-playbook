# S04.M2 round 01 — independent design-drift review

**Verdict: CHANGES REQUIRED**

| Item | Review record |
|---|---|
| Role | Independent, read-only design-drift reviewer, GPT-6.2 Sol High |
| Frozen code/test candidate | `dd7f54466545f36fc8ae5bba328ad05200131ccd` |
| Implementation base | `dec79885519f3e362f309307113fb7b4b91bbc24`, including merged M1 from #73 |
| Approved M2 contract | `ba43312d2997c24e8002f6e162ad108da01a7a8a`; Sharon's approval is quoted in `reviews/status.md` |
| Handover | `546ffa5c56b684d14022ecf20bc317892e102f43` |
| Branch | `stage-04-m2-fake-execution` |

## Scope and checks

Reviewed the actual base-to-candidate diff and behavior against the pinned M2 design, acceptance cases, implementation plan and both decision boards. Cross-checked the stage specifications and milestone ownership, frozen M1 acceptance follow-through at `915e522853f1d61bc15c445398f77f3a06ed4409`, merged M1 contracts, repository instructions and the governed placement, boundary and review rules. The review excluded `app/examples/`. The handover-to-approval diff contains only the handover and survey documents.

| Check | Result |
|---|---|
| Candidate identity, changed paths and `git diff --check` | Verified the candidate at HEAD, no diff errors and no working-tree changes |
| From `app/`, `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | CPython 3.13.5, 194 passed |
| From the repository root, `python3 designs/atlas/build.py --check` | Passed on the review candidate |
| Independent public-interface probes using the project venv from `/tmp` with `-I -B` | Both required findings reproduced with virtual targets through the ordinary harness and fake |

The orchestrator owns the full application gate, fresh installed-wheel evidence and hosted PR check. These were outside this independent run. The review covers simulated behavior. Native path kinds, effective provider policy and real filesystem enforcement remain Stage 05 evidence.

## Required findings

### DD01 — Malformed required scopes can change the simulated policy

**Severity: medium. Disposition: required correction within M2.**

**Expected.** Every explicit declaration is resolved once per occurrence and unsupported mandatory scopes raise `ToolResolutionError` before startup. Lexical normalization preserves the meaning of usable paths. This follows D63/D73/D75 and the preparation contract. [Approved M2 design, lines 82–90](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md#L82-L90)

**Observed.** The merged `ToolRequest` model accepts a nonblank string with an embedded NUL. The fake rejects NUL in a raw action target as unusable (`app/src/agent_playbook/execution/adapters/fake.py:131`), yet its `resolve_tool` only checks the tool ID before returning the original scopes (`fake.py:182`). The preparation loop then normalizes the scopes without validating them (`fake.py:194`). Under working directory `/repo`, a raw scope written in Python as `"docs/not\x00a-file/.."` resolved normally, became `/repo/docs` and let an otherwise unapproved edit to `docs/design.md` succeed. An explicit read denial `"docs\x00"` also resolved and reached session startup, with a successful read and finish. The discrepancy is observable with a single ordinary file target and does not depend on how the fake classifies an undeclared path kind.

**Correction.** Check raw explicit file scopes in the fake before normalization and reject unsupported scopes with the existing resolution error, including adapter, original declaration and reason. Exercise both the session-free resolver and absence of startup on an invocation using such a declaration. Keep the M1 constructor schema intact.

### DD02 — A normalized file action can target a known directory

**Severity: medium. Disposition: required correction within M2.**

**Expected.** The invocation's effective working directory and its ancestors are directories. The fake permits usable virtual file targets and the recursive default applies to the working directory's descendants. An attempt whose normalized target is one of these known directories cannot count as a successful file operation. [Approved M2 design, lines 84–88](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md#L84-L88) · [Stage file-scope specification, lines 108–112](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/specifications.md#L108-L112)

**Observed.** A default-profile `read_file` with working directory `/repo` and `input={"path": "docs/.."}` records `ToolResultObserved(SUCCEEDED)` and returns `completed`. The normalized target equals the scope root and `Path.is_relative_to` includes equality (`app/src/agent_playbook/execution/adapters/fake.py:100`, `:131` and `:136`). This is the known directory already carried by the prepared options, even when the scenario has only one scripted action. A second probe with working directory `/repo/docs`, an explicit read scope of `/repo` and action target `..` also returned a successful read and completed outcome for the known ancestor.

**Correction.** Recognize the effective directory and its ancestors as unusable for a file operation after normalization and keep the existing failed-tool and default-final-result behavior. A focused case can pair the failure with a successful descendant. The check needs only existing invocation-local path data.

## Advisory

### DD03 — Conflicting virtual target kinds are unspecified

**Severity: advisory. Disposition: no candidate change requested.** An action sequence targeting both `docs/ref` and `docs/ref/child` assigns two incompatible virtual roles to `docs/ref`. The approved M2 inputs contain no file/directory kind metadata, while portable scope strings may denote either kind. The candidate describes scripted targets as files and their parent components folders (`app/src/agent_playbook/execution/adapters/README.md:6`; implementation comment at `fake.py:101`). For consistent virtual fixtures, component-aware matching yields the required exact-file and directory-descendant observations. The pinned package supplies no conflict definition or outcome. I agree with the focused Astra scope assessment on this issue. Any future need for explicit kind metadata or contradictory-fixture semantics belongs with the design owner. DD02 is distinct because the existing contract already establishes the kind of the working directory.

## Conforming areas

- `execution/harness.py:10` preserves the generic M1 adapter binding. The harness awaits start, invokes the adapter once with the original request and per-run handler, awaits finish only after normal adapter return, and returns the same result object. `test_harness.py:45` and `:68` exercise a separate typed adapter implementation.
- `execution/adapters/fake_mapper.py:17` and `:62` contain the concrete fake message typing and pure mapping. Metadata produces zero events, the mapper constructs a whole ordered event list before delivery, and the result event retains missing relationship evidence and known/unknown status. Production imports of those types are confined to the fake. The new runtime modules use the standard library and the existing execution contracts. The action snapshot reuses M1's iterative JSON validation and export without a shared API amendment.
- `execution/adapters/fake.py:189`, `:233`, `:240` and `:273` keep prepared options, session and action traversal local to each invocation. Delivery awaits each callback before proceeding and disconnect is checked after its result callback. The acquired fake session's synchronous close is called once on each success or exception path. The exception path preserves the primary with a bare re-raise and adds a secondary cleanup diagnostic. The independent suite exercised overlap before startup, overlap during delivery, overlapping disconnects, cancellation and cleanup faults.
- Runtime changes are confined to the approved harness, fake and mapper paths, with maintained execution tests and responsibility notes. The candidate adds no guarded amendment or shared contract change, SDK dependency or production integration. M3 demo code, M4 workflow wiring, native providers, hooks and production observability remain outside this diff.
- The three package and test responsibility notes reflect the introduced Python internals. There is no new supported CLI command, public configuration, installation workflow or maintained product workflow to document in `app/docs/`. The implementation PR retains milestone-local evidence. The Atlas check passes and the unmerged candidate supplies no Current-view status promotion.
