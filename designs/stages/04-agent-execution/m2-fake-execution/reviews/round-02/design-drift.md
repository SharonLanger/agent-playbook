# S04.M2 round 02 — independent design-drift review

**Verdict: CHANGES REQUIRED**

| Item | Review record |
|---|---|
| Role | Independent, read-only design-drift reviewer, GPT-6.2 Sol High |
| Frozen code/test candidate | `99b380d1c857a415d3e9312f498d81847c4bfc6d` |
| Round 01 candidate | `dd7f54466545f36fc8ae5bba328ad05200131ccd` |
| Implementation base | `dec79885519f3e362f309307113fb7b4b91bbc24`, including merged M1 from #73 |
| Approved contract and handover | `ba43312d2997c24e8002f6e162ad108da01a7a8a` and `546ffa5c56b684d14022ecf20bc317892e102f43` |
| Branch | `stage-04-m2-fake-execution` |

## Scope and checks

Reviewed the new candidate against the pinned M2 design, test cases, plan, decision boards and the merged M1 contracts. Compared it with the implementation base and with the previous review candidate. Rechecked the fake's policy preparation, lexical path evaluation, invocation ownership, expanded tests and the milestone's documentation record. The personal sandbox was excluded.

| Check | Result |
|---|---|
| Candidate identity, changed paths and `git diff --check` | Verified the candidate at HEAD and a clean working tree. The complete base-to-candidate diff has no whitespace errors. |
| From `app/`, `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | CPython 3.13.5, 199 passed. |
| From the repository root, `python3 designs/atlas/build.py --check` | Passed on the frozen candidate. |
| Public-interface probes using the project venv from `/tmp` with `-I -B` | Reproduced DD04. Confirmed DD01 and DD02 corrected, including a valid descendant positive control. |

The full application gate, fresh installed-wheel verification and hosted PR check belong to the orchestrator. The review used the source checkout and the project venv. All operation probes used virtual paths and the ordinary harness, fake and mapper.

## Prior findings

| ID | Severity | Expected and observed behavior | Disposition |
|---|---|---|---|
| DD01 | Medium | The fake checks raw explicit file scopes for NUL before any lexical normalization and reports the original declaration, adapter and reason. The approved path declares failure before startup. The resolver now rejects the original malformed approval and denial, and an independent probe confirms the same for availability. In all three groups the direct resolver raised `ToolResolutionError` and the harness delivered only start on the failed invocation. The maintained cases assert no session, messages or attempts. `app/src/agent_playbook/execution/adapters/fake.py:184`; `app/tests/execution/test_fake_preparation.py:490`. | Closed for explicit declarations. DD04 covers the separate working-directory input. |
| DD02 | Medium | The known working directory and its ancestors are unusable file targets. The fake now checks the normalized target against the working directory's ancestry. Public runs for `docs/..` and the absolute working directory, plus `..` with the ancestor explicitly available, all reported a failed tool and returned a failed result. The result identity at finish was preserved. A normalized descendant still yielded successful tool and execution results. `app/src/agent_playbook/execution/adapters/fake.py:136`; `app/tests/execution/test_fake_preparation.py:266`. | Closed. |
| DD03 | Advisory | Inconsistent virtual file and directory roles remain unspecified by M2. `designs/stages/04-agent-execution/m2-fake-execution/follow-ups.md:3` now records the question for the originating design owner and retains Stage 05's native responsibilities. | Recorded as F01. No implementation change requested. |

## Required finding

### DD04 — Malformed working directory silently changes the effective permission root

**Severity: medium. Disposition: required correction within fake invocation preparation.**

**Expected.** The fake uses a supplied working directory as its invocation base and uses that same base for its default availability and the recursive scope of file declarations with omitted or empty values. A configured base containing NUL cannot identify a usable directory. Detect it before lexical normalization can turn it into a different working directory or capability. The current fake already rejects NUL in explicit scope strings and raw action targets. [Approved M2 design, lines 82–90](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md#L82-L90) · [Stage specification, lines 108–122](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/specifications.md#L108-L122)

**Observed.** Merged `SystemSettings` accepts nonblank strings (`app/src/agent_playbook/execution/system_settings.py:12`). The fake calls `abspath` on the raw setting and starts a session using the resulting root (`app/src/agent_playbook/execution/adapters/fake.py:282`). Its default availability and empty file-rule scopes then use that normalized directory (`fake.py:202` and `:209`). A public run with `working_directory="/repo/not\x00a-directory/.."`, the default available tools and `auto_approved=(ToolRequest("edit_file"),)` reported a successful simulated edit at `/repo/docs/design.md` and a completed result with finish. The NUL component vanished during normalization, granting availability and auto-approval under `/repo`. A control request for the same action and permissions with usable working directory `/repo/project` reported an unavailable edit and a failed execution. A separate public probe also observed successful default read access after the malformed base was normalized.

**Correction.** Reject NUL in the raw configured working directory in the fake, before `abspath`, options preparation and session startup. A descriptive `ValueError` can identify the setting and violated rule without changing M1's model or tool resolution contract. Anchor a regression to the ordinary harness path, a discarded invalid component and zero session starts. Preserve the default process directory behavior and ordinary relative or absolute lexical normalization.

## Scope and regression assessment

The new runtime changes are confined to the two checks in `fake.py`. The harness, fake mapper, lifecycle and stream loop are unchanged since the first review. Test changes strengthen current-directory capture and the complete scope assertions at both overlap points. There are no guarded amendments, SDK imports or native filesystem operations in the runtime diff. The documented fixture ambiguity remains with its design owner. The candidate has no CLI, configuration, installation or maintained product workflow changes requiring public documentation. The Atlas check passes and the unmerged candidate supplies no Current-view status promotion.
