# Stage 04 M1 design-drift review · Round 01

**Verdict · CHANGES REQUIRED**

- Reviewer role and model · Independent design-drift reviewer, `gpt-6.2-sol` with High reasoning effort.
- Candidate · `04c8363bbb6bfcb6be70bec904476ac02c5318a2`, direct child of implementation base `d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7`.
- Approved contract · `915e522853f1d61bc15c445398f77f3a06ed4409`. Sharon approved the design, test cases, plan and M1 ownership and placement at that revision. The guarded architecture and structure prose belongs to the originating design session's separate change. [Frozen M1 package](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) · [Approval record in PR #72](https://github.com/SharonLanger/agent-playbook/pull/72)
- Scope · Compared the candidate production and test diff with the frozen declarations, decisions, milestone boundary and allowed dependencies. The checkout was clean at review, and this review was read-only for the candidate.

## Required finding

### M1-DD-01 · Medium · JSON leaf values and keys can retain mutable source aliases

**Expected.** D56 and D61 require the event payload to be a deep immutable snapshot and the export to produce fresh JSON-compatible data. D66 and the constructor contract take ordinary JSON-shaped Python data. D54/D55 require unsupported values to raise at construction and identify the model, field and rule. [Frozen design, lines 37–41 and 112–127](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/design.md#L112-L127) · [Shared specification, lines 25–39](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/specifications.md#L25-L39)

**Observed.** `_freeze_json` returns `isinstance`-accepted `int`, `float` and `str` subclass instances by identity. The object branch also retains a `str` subclass key by identity. `to_json_value` copies dict/list containers but passes through those same keys and scalars. Ordinary subclasses can carry mutable attributes. With an `int` subclass value and `str` subclass key that each carried a list attribute, both `ToolCallObserved.input` and `ToolResultObserved.output` exposed the original objects. Appending through the producer's list or through a scalar or key reached from the export changed state observable in each stored event. These mutations used the payload API and ordinary list operations. [Candidate JSON snapshot and export, lines 130–167](https://github.com/SharonLanger/agent-playbook/blob/04c8363bbb6bfcb6be70bec904476ac02c5318a2/app/src/agent_playbook/execution/events.py#L130-L167)

**Disposition.** Open. Restrict accepted JSON scalars and object keys to plain JSON types, rejecting unsupported subclasses at construction with a path-specific `TypeError`. Keep ordinary booleans, integers, finite floats, strings and `None` distinct. The native mapper owns conversion before construction. Add regression coverage for the leaf and key cases in both tool-event constructors. This finding applies to JSON payloads. The event ID and free-text fields have their own verbatim string contracts.

The following dependency-free probe reproduced the aliases in both constructors on CPython 3.13.5. The four assertions passed, confirming the drift.

```python
from agent_playbook.execution.events import (
    ToolCallObserved, ToolResultObserved, ToolStatus, to_json_value,
)

class Number(int):
    pass

class Key(str):
    pass

number = Number(7)
key = Key("files")
number.metadata = []
key.metadata = []
payload = {key: [number]}
snapshots = (
    ToolCallObserved(None, "read_file", payload).input,
    ToolResultObserved(None, payload, ToolStatus.SUCCEEDED).output,
)
for snapshot in snapshots:
    exported = to_json_value(snapshot)
    assert next(iter(snapshot)) is next(iter(exported)) is key
    assert snapshot["files"][0] is exported["files"][0] is number
    number.metadata.append("producer mutation")
    next(iter(exported)).metadata.append("export mutation")
    assert snapshot["files"][0].metadata[-1] == "producer mutation"
    assert next(iter(snapshot)).metadata[-1] == "export mutation"
```

## Conformance evidence

- The 19 added paths are the approved sibling packages, their initializers and the four maintained execution test files. The role ABC imports shared execution events. Execution production code imports only its own package modules and the Python standard library. The existing package root is side-effect-free. The three ABCs and callable occupy separate modules. Their method signatures, generics, keyword-only callback and shared tool-resolution exception match the approved declarations. [Candidate diff](https://github.com/SharonLanger/agent-playbook/compare/d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7...04c8363bbb6bfcb6be70bec904476ac02c5318a2)
- The five fixed event tags, status enums, nullable tool IDs and terminal-result identity match the constructor table. Ordinary nested JSON dict/list inputs are detached and frozen as mapping proxies and tuples. Construction distinguishes type and value errors, rejects forbidden container/value shapes and cycles, and permits shared acyclic children. Export preserves ordinary scalar types and creates fresh dict/list containers. M1-DD-01 records the exception to the deep-copy property. [Candidate event implementation](https://github.com/SharonLanger/agent-playbook/blob/04c8363bbb6bfcb6be70bec904476ac02c5318a2/app/src/agent_playbook/execution/events.py)
- The request and result validations match their declared fields. The four settings groups have fresh defaults, distinct portable model tier and effort enums and a single typed `ToolRequest` used by the resolver, tools and permission groups. Construction preserves omitted, `None`, empty and explicit settings distinctions where specified. The current file-tool IDs enable only local nonblank path validation. Unknown nonblank tool IDs remain available for later resolver handling, and the diff introduces no filesystem policy engine or file operation.
- The candidate adds no production harness, fake/native implementation, demo role, workflow, context propagation, telemetry or runtime hook. Concrete roles, adapters and mappers occur in small contract test stubs. There is no CLI change, user-facing configuration format, result-output change or new installation requirement, so the importable foundation adds no procedure to the official guides. The diff contains no guarded document edits or navigation changes.

## Checks and limits

- `git rev-parse HEAD HEAD^`, `git status --porcelain` and `git diff --name-status <base> <candidate>` confirmed the reviewed revision, direct base, clean checkout and file scope. `git diff --check <base> <candidate>` exited 0.
- From `app/`, `XDG_DATA_HOME=/tmp/s04m1-xdg-data XDG_CACHE_HOME=/tmp/s04m1-xdg-cache XDG_CONFIG_HOME=/tmp/s04m1-xdg-config PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` passed all 86 tests in 1.68 seconds. This run included the standalone import gate and positive/negative Pyright contract fixtures. The alias probe above is independent of the suite.
- From the repository root, `python3 designs/atlas/build.py --check` exited 0 for references, hierarchy, guards, sandbox boundaries and freshness. The personal examples were not accessed in the review.
- This review did not run the all-app quality gate or installed-wheel check. Acceptance-ID coverage is the independent test-gap review's responsibility. Harness sequencing and cleanup, permission enforcement, file operations and native provider parity remain allocated to their approved later milestones. This verdict covers the candidate SHA above.
