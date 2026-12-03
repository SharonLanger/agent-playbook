# Stage 04 M1 design-drift review · Round 02

**Verdict · PASS**

- Reviewer role and model · Independent design-drift reviewer, `gpt-6.2-sol` with High reasoning effort.
- Candidate · `619afa70e9b1b2cc6ed8a8e8178c0b1c4e4c53bb`, direct child of round 01 candidate `04c8363bbb6bfcb6be70bec904476ac02c5318a2`. Implementation base · `d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7`.
- Approved contract · `915e522853f1d61bc15c445398f77f3a06ed4409`. Sharon approved the design, test cases, plan and M1 ownership and placement at that revision. The guarded architecture and structure prose is separate originating-design-session work. [Frozen M1 package](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models) · [Approval record in PR #72](https://github.com/SharonLanger/agent-playbook/pull/72)
- Scope · Compared the full candidate diff from the implementation base with the frozen contract, including the round 01 finding, the production correction, associated tests and milestone exclusions. The checkout was clean and the review was read-only for the candidate. [Full candidate diff](https://github.com/SharonLanger/agent-playbook/compare/d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7...619afa70e9b1b2cc6ed8a8e8178c0b1c4e4c53bb)

## Prior finding

### M1-DD-01 · Medium · JSON leaf values and keys can retain mutable source aliases

**Expected.** D54/D55 reject unsupported input immediately with an attributed diagnostic. D56/D61/D66 require deep immutable snapshots of accepted JSON payloads and fresh JSON-compatible exports. [Frozen JSON and validation contract](https://github.com/SharonLanger/agent-playbook/blob/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models/design.md#L112-L127)

**Observed.** The snapshot routine now passes through only plain scalar leaves, retains the finite-float rule, and rejects a nonplain string key before storing it. Both tool-event constructors report the model, field and nested location with `TypeError` for the reproduced key and scalar subclass cases. The export consumes already validated frozen data, so the original aliases cannot reach that surface. An independent plain-input check preserved `None`, bool, int, finite float and str types, detached a shared source list, and produced a second export unaffected by a mutation to the first. The correction stays at the JSON payload boundary, preserving the separate verbatim string contract for event IDs and free text. [Candidate validation and export](https://github.com/SharonLanger/agent-playbook/blob/619afa70e9b1b2cc6ed8a8e8178c0b1c4e4c53bb/app/src/agent_playbook/execution/events.py#L130-L170)

**Disposition.** Fixed in this candidate. The independent runtime probe verified all eight attributed constructor rejections across both event constructors, using nested `int`, `float` and `str` subclass leaves and a nested `str` subclass key. Round 02 test cases also cover both constructors and the nested diagnostic. [Candidate regression tests](https://github.com/SharonLanger/agent-playbook/blob/619afa70e9b1b2cc6ed8a8e8178c0b1c4e4c53bb/app/tests/execution/test_events.py#L415-L457)

## Scope and regression assessment

- The base comparison still adds only the approved sibling `agents/` and `execution/` source paths and four maintained test files. The round 01 comparison changes one production module, `execution/events.py`, and three test modules. Ownership, production standard-library dependencies and the separate ABC/callback declarations conform to D24–D26 and C01/Q12.
- The five tags and union, enum names and values, nullable tool IDs, result object identity, four fresh settings defaults, shared `ToolRequest`, allowed local construction constraints, and `None` versus empty distinctions still match the constructor tables. Both ordinary JSON containers and the read-only views keep their approved representations. The strengthened tests check the declared enum membership, negative override against the ABC, diagnostic attribution and mutation rejection at the root and nested mapping levels.
- Concrete behavior stays in contract stubs. Production harness, real or fake runtime implementation, context, workflow wiring, telemetry, permission enforcement and actual file operations remain later milestones. The candidate does not change CLI behavior, end-user configuration, supported workflow output or installation, and adds no procedure to the official guides. The diff contains only production and test code within the agreed M1 paths.
- No new design-drift findings observed.

## Checks and limits

- `git rev-parse HEAD HEAD^`, `git merge-base --is-ancestor <base> <candidate>`, `git status --porcelain`, and `git diff --name-status` for both the implementation base and round 01 baseline confirmed the candidate, ancestry, clean checkout and file scope. `git diff --check` exited 0 for both ranges.
- From `app/`, `XDG_DATA_HOME=/tmp/s04m1-xdg-data XDG_CACHE_HOME=/tmp/s04m1-xdg-cache XDG_CONFIG_HOME=/tmp/s04m1-xdg-config PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` passed all 92 tests in 2.43 seconds, including the fresh-process dependency gate and positive and negative Pyright fixtures.
- From the repository root, `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=app/src app/.venv/bin/python -S -` ran the alias regression probe on CPython 3.13.5. The probe tried `{'files': [value]}` with each subclass leaf and `{'files': [{key: 'docs'}]}` with the subclass key in both constructors. Each attempt raised `TypeError` naming the event class, field and nested path. Plain scalar preservation, producer/export isolation, nonfinite float rejection and verbatim event text also passed in that process.
- From the repository root, `python3 designs/atlas/build.py --check` exited 0 for references, hierarchy, guards, sandbox boundaries and freshness. The personal examples were not accessed in this review.
- This review did not run the all-app quality gate or installed-wheel check. Comprehensive acceptance-ID mapping belongs to the separate test-gap review. Native parity, filesystem effects, and harness lifecycle and cleanup are outside M1. The verdict applies to the candidate SHA recorded above.
