# S04.M2 implementation review status

## Approval

Sharon's message in the implementation session is the approval reference. The approved contract is [ba43312d2997c24e8002f6e162ad108da01a7a8a](https://github.com/SharonLanger/agent-playbook/commit/ba43312d2997c24e8002f6e162ad108da01a7a8a).

> I approve the S04.M2 design, test cases, implementation plan and paths at commit ba43312d2997c24e8002f6e162ad108da01a7a8a. Start implementation. Record this message and SHA as my approval reference.
>
> Follow the updated handover:
> https://github.com/SharonLanger/agent-playbook/blob/546ffa5c56b684d14022ecf20bc317892e102f43/designs/stages/04-agent-execution/m2-fake-execution/codex-handoff.md
>
> Use GPT-6.2 Sol High for orchestration, coding and both independent reviews. Use GPT-6.2 Astra High for unusual technical issues as described in the handover. If blocked, return the evidence and options to me.
>
> Open a separate draft implementation PR targeting main. Keep #74 and #45 open. Return the reviewed commit, both verdicts and test evidence for my review before any merge.

## Implementation base

- Branch `stage-04-m2-fake-execution` targets `main` from `dec79885519f3e362f309307113fb7b4b91bbc24`. GitHub compare verified no intervening changes since the handover's checked base. That base includes S04.M1 from #73.
- Design PRs [#74](https://github.com/SharonLanger/agent-playbook/pull/74) and [#45](https://github.com/SharonLanger/agent-playbook/pull/45) were open drafts at preflight. #74 is on handover revision `546ffa5c56b684d14022ecf20bc317892e102f43`. The two commits differ only by the handover and survey documents.
- `python3 designs/atlas/build.py --check` passed on the implementation base. The viewer difference documented for the Stage 04 design branch belongs to that branch.
- The interpreter and environment use CPython 3.13.5 and uv 0.13.6. `uv sync --locked --python 3.13.5` succeeded after replacing the initially selected uv 0.13.9 with the required version.

## Scope and placement

The milestone uses the merged M1 request, result, adapter, callback and mapper contracts. The harness owns the shared start, invoke and finish sequence. The fake and mapper belong under execution adapters and use virtual actions, path scopes and deterministic fixtures. Tests remain under `app/tests/execution/`. This follows D22, D42–D49, D58–D64, D75–D77 and D79–D89 in the pinned package. The agent execution and harness explorations were consulted for boundaries and their deferred hooks, native SDKs and advanced lifecycle proposals. The approved package authorizes no guarded amendments.

## Review history

| Round | Frozen code/test candidate | Implementation | Design drift | Test gaps | Disposition |
|---|---|---|---|---|---|
| 01 | `dd7f54466545f36fc8ae5bba328ad05200131ccd` | [Implementation](round-01/implementation.md) | [CHANGES REQUIRED](round-01/design-drift.md) | [CHANGES REQUIRED](round-01/test-gap.md) | [Findings and evidence](round-01/orchestrator.md) |
| 02 | `99b380d1c857a415d3e9312f498d81847c4bfc6d` | [Implementation](round-02/implementation.md) | [CHANGES REQUIRED](round-02/design-drift.md) | [PASS](round-02/test-gap.md) | [Findings and evidence](round-02/orchestrator.md) |
| 03 | `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` | [Implementation](round-03/implementation.md) | [PASS](round-03/design-drift.md) | [PASS](round-03/test-gap.md) | [Findings and verification](round-03/orchestrator.md) |

Round 01 findings DD01, DD02, TG01 and TG02 were routed to the coder for round 02. DD03 is an advisory covered by [F01](../follow-ups.md). The test maps in the coder and test-gap reports name executable pytest assertions and record which round-01 checks needed stronger discrimination.

Round 02 closed DD01, DD02, TG01 and TG02. The design reviewer routed DD04 for round 03.

Round 03 closed DD04. Both reviewers passed the same frozen code/test candidate `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231`. Three of three rounds were used. There are no open required review findings. DD03 remains an advisory for the design owner.

- [Final acceptance map and independent test evidence](round-03/test-gap.md) traces all M2-T01–T09 assertions and the survey regressions. The execution suite passed 201 cases, including 105 M2 cases. The application gate passed 781 tests.
- [Final release, wheel, Atlas and environment evidence](round-03/orchestrator.md) includes the exact commands, tested revision, wheel digest, isolated smoke source and resolved module origins.
- The post-candidate commit adds this status and the round 03 reports. See [draft PR #76](https://github.com/SharonLanger/agent-playbook/pull/76) for the exact published head, candidate-to-head comparison and hosted PR quality. Sharon and the originating design session review the diff before accepting or authorizing merge.

## Final design review correction authorization

Sharon's continuation message in the implementation session on 2026-12-11 authorizes this scoped reopening:

> Continue S04.M2 on the existing draft PR #76. I authorize round 4 to fix the directory-target issue found in final design review. If either independent reviewer finds that the same correction still needs work, I also authorize round 5. Stop as soon as both reviewers pass the same candidate. Record this message as my authorization for the additional rounds.

The authorized correction is the fake-only M2-T04 directory action target finding. Its three literal targets are `docs/`, `docs/.` and `docs/sub/..`, for each of read, edit and write. The case uses one action, a recursive `docs/` scope, and preapproval for edits and writes. Delivery must include the original call, the matching failed tool result and normal finish with the same failed result returned to the caller. Within that same scope, `docs/sub/../guide.md` must still succeed and `docs/../outside.md` must still fail. The pinned approval, initial three rounds and [F01](../follow-ups.md) remain the historical record. Guarded registration belongs to the originating design session on #74.

GitHub and the clean local checkout verified the continuation starts at the previously published head `2e1113b41b9637b3e8fd4b8de05030ca669bfbd2` of draft [#76](https://github.com/SharonLanger/agent-playbook/pull/76), with main still at `dec79885519f3e362f309307113fb7b4b91bbc24`. The application tree matches the previously reviewed candidate `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231`. The original approval at `ba43312d2997c24e8002f6e162ad108da01a7a8a` governs the design. Round 05 is conditional on either independent reviewer requiring further work on this same correction.

## Round 04 final review disposition

The design-drift and test-gap reviewers independently returned **PASS** on the same frozen candidate `27b578cea66e4426882ec400b31891550e821e37`. DD05, the final design-review directory-target finding, is closed. Four total rounds were used. Conditional round 05 was unused.

- [Implementation and prior-runtime red evidence](round-04/implementation.md)
- [Independent design drift — PASS](round-04/design-drift.md)
- [Independent test gaps — PASS, updated M2-T04 map](round-04/test-gap.md)
- [Orchestrator disposition and local verification](round-04/orchestrator.md)

Nine scoped directory cases failed for the intended reason against the previous runtime and passed against the correction. Three lexical scope controls also passed. The full execution suite passed 213 tests, including 117 M2 cases. The full gate passed 793 tests. The clean installed-wheel check verified both directory failures and a valid read, with finish/caller identity. Prior required findings remain closed. DD03/[F01](../follow-ups.md) remains advisory.

The post-candidate diff adds the four round 04 reports and updates this status. [Draft PR #76](https://github.com/SharonLanger/agent-playbook/pull/76) records the exact published head and hosted quality result. The originating design session owns guarded registration on #74. Sharon's separate acceptance and merge decision remain pending.

## Folder-permission correction authorization

Sharon directed continuation on the existing draft implementation PR #76 and supplied this authorization in the implementation session on 2026-12-11:

> I authorize round 5 for the folder-permission finding below. I also authorize round 6, without asking me again, if either independent reviewer or the originating design reviewer identifies a remaining correctness or test gap in this same area. Stop early when the finding is closed, both independent reviewers pass the same candidate, and verification passes. If a fix requires a new design decision, or required findings remain after round 6, return the evidence and options to me. Record this message as my authorization.

The request concerns directory evidence carried by a permission declaration. Under `/repo`, the explicit recursive scope `docs/` must allow its permitted file descendants and disallow a file operation targeting that directory as `docs`, `./docs` or `/repo/docs`. Sharon required red evidence on the round 04 runtime for read, edit and write, continued support for extensionless files and lexical path normalization, and adversarial checks for denial precedence, overlapping scopes and additional grants. The correction stays in the fake. F01, M1 and the guarded design remain separate.

GitHub and the clean checkout verified the starting published head `d34db6e5992dfa3ad32c4250fd96851f5c1e2856` with main at `dec79885519f3e362f309307113fb7b4b91bbc24`. Its application tree matches the round 04 candidate `27b578cea66e4426882ec400b31891550e821e37`. The approved design is `ba43312d2997c24e8002f6e162ad108da01a7a8a`. All four earlier rounds are retained.

## Round 05 final review disposition

The design-drift and test-gap reviewers independently returned **PASS** on frozen candidate `d4347d072229be22445ea3ae3bb152fbae491478`. DD06, the folder-permission finding, is closed. Five total review rounds were used. Conditional round 06 was unused.

- [Implementation and prior-runtime regression evidence](round-05/implementation.md)
- [Contract-derived expectations recorded before candidate inspection](round-05/design-expectations.md)
- [Independent design drift — PASS](round-05/design-drift.md)
- [Independent test gaps — PASS, updated acceptance map and adversarial controls](round-05/test-gap.md)
- [Orchestrator disposition, exact gate commands and installed-wheel evidence](round-05/orchestrator.md)

All nine public directory-alias regressions failed at the intended tool status assertion against the prior runtime and passed against the candidate. Extra grants preserved denied edits and known directories. Isolated faults confirmed the tests detect skipped denial, overbroad approval and directory evidence leaking across overlapping runs. The execution suite passed 231 tests, including 135 M2 cases. The full gate passed 811 tests. Clean wheel and isolated verification passed for directory failures, valid reads and the retained prior cases. DD03/[F01](../follow-ups.md) remains advisory.

The post-candidate diff adds round 05 review evidence and this status update. [Draft PR #76](https://github.com/SharonLanger/agent-playbook/pull/76) records the exact published head and hosted quality for that head. The original approval and the four earlier round reports are retained. Guarded registration remains with the originating design session on #74. Sharon's separate acceptance and merge decision remain pending.
