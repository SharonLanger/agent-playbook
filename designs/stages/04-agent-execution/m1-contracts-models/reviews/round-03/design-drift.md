# Stage 04 M1 design-drift review · Round 03

**Verdict · PASS**

- Reviewer role and model · Independent design-drift reviewer, `gpt-6.2-sol` with High reasoning effort.
- Candidate · `e62259bcb5ad418562152ee92bdd99effd33f0dd`. Implementation base · `d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7`. Previous code/test candidate · `619afa70e9b1b2cc6ed8a8e8178c0b1c4e4c53bb`. Previous PR head · `feddffda5050cbf97f78e4e050b3e808532fb729`.
- Approved contract · `915e522853f1d61bc15c445398f77f3a06ed4409`. Sharon approved the design, tests, plan and M1 ownership and placement at this revision. The originating design session owns the separate guarded architecture and structure text. [Frozen M1 package](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) · [Approval record in PR #72](https://github.com/SharonLanger/agent-playbook/pull/72)
- Scope · Reviewed the overall M1 base comparison and the round 03 production and test changes for D54–D56/D61/D66, both required finding dispositions and regressions against the frozen contract. The review was read-only for the candidate, and the checkout was clean before and after. [Full candidate diff](https://github.com/SharonLanger/agent-playbook/compare/d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7...e62259bcb5ad418562152ee92bdd99effd33f0dd) · [Round 03 diff](https://github.com/SharonLanger/agent-playbook/compare/feddffda5050cbf97f78e4e050b3e808532fb729...e62259bcb5ad418562152ee92bdd99effd33f0dd)

## Findings and dispositions

### M1-FR-01 · Required · Deep JSON snapshots, export and cycle diagnostics

**Expected.** Both event payload positions accept ordinary decoded JSON at 600 levels, freeze it completely, and export equivalent fresh ordinary containers. A cycle at the same depth raises `ValueError` with the exact event field and full offending path. The process recursion limit stays unchanged. The result must satisfy the existing JSON, immutability and exception contract. [Frozen design, lines 112–127](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/design.md#L112-L127)

**Observed.** The candidate completes both 600-level cases and rejects both 600-level cycles. The full messages equal `ToolResultObserved.output` or `ToolCallObserved.input['tree']`, followed by 600 `[0]` segments and ` contains a cycle in the JSON payload`. The recursion limit was 1000 before and after. The freeze traversal keeps one stack frame per active container and removes its identity at completion, preserving rejection of back edges and permitting shared acyclic children. It records the path incrementally through child descent and unwinds it at attachment. Export uses its own stack and enqueues children in reverse so the resulting output preserves the source insertion and array order. It allocates fresh dicts and lists on each traversal. [Candidate traversal, lines 151–234](https://github.com/SharonLanger/agent-playbook/blob/e62259bcb5ad418562152ee92bdd99effd33f0dd/app/src/agent_playbook/execution/events.py#L151-L234) · [Deep regression tests, lines 475–520](https://github.com/SharonLanger/agent-playbook/blob/e62259bcb5ad418562152ee92bdd99effd33f0dd/app/tests/execution/test_events.py#L475-L520)

**Disposition.** Fixed. I reproduced both 600-level round trips and exact cycle messages. An independent probe also verified both constructors with 1100 alternating object and array levels, ordered mixed siblings and empty containers, producer and exported-container isolation, plain scalar types, and full paths for a cycle to a non-root ancestor and a non-finite number. [Frozen snapshot contract](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/design.md#L37-L45)

### M1-DD-01 · Medium · JSON leaf values and keys can retain mutable source aliases

**Expected.** The snapshot contains only plain JSON scalar leaves and string keys. An unsupported subclass must be rejected during construction with the model, payload field, nested location and expected kind.

**Observed.** The exact runtime scalar and key type checks remain on both event paths. An independent rerun produced all eight expected `TypeError` rejections across the constructors for three mutable scalar subtypes and a mutable string key subtype. Plain bool, int, float, str and null retained their types through nested freeze and export. [Candidate scalar/key validation](https://github.com/SharonLanger/agent-playbook/blob/e62259bcb5ad418562152ee92bdd99effd33f0dd/app/src/agent_playbook/execution/events.py#L138-L190) · [Regression tests](https://github.com/SharonLanger/agent-playbook/blob/e62259bcb5ad418562152ee92bdd99effd33f0dd/app/tests/execution/test_events.py#L415-L457)

**Disposition.** Remains fixed. No new required design-drift findings.

## Scope and regression evidence

- The base comparison adds the approved `agents/` and `execution/` siblings and four maintained execution test files. It also carries the earlier review evidence under the permanent M1 review path. The round 02 candidate-to-PR-head comparison consists of those reports alone, and the round 03 comparison adds only changes in `execution/events.py` and `tests/execution/test_events.py`. The frozen package and guarded architecture and structure files are absent from the diff.
- The role still consumes the shared event union, and execution owns event data and the separate adapter, mapper and callback interfaces. Production dependencies remain Python standard library plus imports within the M1 packages. The three ABCs, keyword-only callback, typed resolver and shared error, five event tags, terminal result object identity, settings defaults and permission data match the pinned declarations. The existing CLI, user configuration, workflow results and release inputs add no user-facing procedure to document.
- Any concrete roles, adapters and mappers remain contract-test stubs. No harness, context or workflow integration, logging, tracing, actual file operation, native runtime or permission engine appears in the production diff. No personal examples were accessed.

## Checks and limitations

- `git rev-parse HEAD HEAD^`, `git status --porcelain`, and `git diff --name-status` checked the candidate, parent, overall file scope and candidate-to-PR-head transitions. `git diff --check` exited 0 for the implementation-base and previous-PR-head comparisons.
- From `app/`, `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/s04m1-evidence/round-03-deep-probe.py` exited 0 on CPython 3.13.5. The two deep exports exactly matched their encoded JSON inputs, and both cycle messages matched in full.
- From the repository root, `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=app/src app/.venv/bin/python -S -` ran independent checks for the eight alias rejections, 1100-level mixed nesting, exact cycle and non-finite-number diagnostics, and 500 fixed-seed ordered round trips split across the two constructor paths. Every assertion passed. The recursion limit remained 1000.
- From `app/`, `XDG_DATA_HOME=/tmp/s04m1-xdg-data XDG_CACHE_HOME=/tmp/s04m1-xdg-cache XDG_CONFIG_HOME=/tmp/s04m1-xdg-config PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` passed all 96 tests in 1.77 seconds, including the standalone import gate and positive/negative Pyright contract fixtures.
- `python3 designs/atlas/build.py --check` exited 0 for references, hierarchy, guards, sandbox boundaries and freshness. This review did not independently rerun the all-app or installed-wheel gates. Full acceptance-ID mapping belongs to the independent test-gap review. Future harness lifecycle, permission enforcement and native parity are outside M1. This verdict applies to the frozen candidate SHA above.
