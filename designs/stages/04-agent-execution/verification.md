# Documentation verification

## M3 acceptance and stage reconciliation — 2026-12-14

The M3 design, test cases, implementation plan and milestone board match the [approved revision](https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent). The `app/` tree at the [#78](https://github.com/SharonLanger/agent-playbook/pull/78) merge [9f95ad5b](https://github.com/SharonLanger/agent-playbook/commit/9f95ad5b7bf4bba84a4fc5ed968f8cc7f8c63fb5) matches the reviewed candidate `07959775`. The entire merge tree matches the published head `44e8c284`. The [final design review](m3-demo-agent/reviews/final-design-review.md) records the successful Linux gate, the [macOS release check](https://github.com/SharonLanger/agent-playbook/actions/runs/49298446078), installed-wheel verification and the separate Langfuse fixture follow-up.

The [M3 acceptance record](m3-demo-agent/README.md#milestone-status) documents Sharon’s acceptance. The stage index and Atlas catalog now point to M4 as the next design. The updated Atlas catalog passed a temporary build and freshness check. [D53](decisions.md#shared-navigation-exception) assigns publication of the generated viewer to Sharon.

## M2 acceptance and stage reconciliation — 2026-12-11

The three registered M2 documents match the [approved M2 package](https://github.com/SharonLanger/agent-playbook/tree/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution) byte for byte. The `app/` tree at the [#76](https://github.com/SharonLanger/agent-playbook/pull/76) merge [4a199732](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) matches the [reviewed candidate](https://github.com/SharonLanger/agent-playbook/commit/d4347d072229be22445ea3ae3bb152fbae491478). Both independent reviewers passed round five. The [review index](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/reviews/status.md) preserves the earlier findings and their dispositions. The [round-five verification](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/reviews/round-05/orchestrator.md) records 231 passing execution tests, 811 passing tests in the full gate, and installed-wheel checks. [F01](https://github.com/SharonLanger/agent-playbook/blob/bb3e12ef5b6fa6f75bf0101955a2979bd5353d02/designs/stages/04-agent-execution/m2-fake-execution/follow-ups.md) remains advisory for inconsistent virtual paths.

The [milestone index](README.md#canonical-milestone-and-readiness-index) marks M2 complete and M3 ready for detailed design. The [guarded register](../../governance/guarded-files.md#s04m2-approved-baseline--2026-12-11) records the approved baseline. The Atlas catalog reflects M2 acceptance. The revised catalog, guarded paths and hierarchy passed a clean temporary Atlas build and freshness check. Changed Markdown links and anchors resolved. The committed viewer was already stale at design head `546ffa5c`. The [D53 navigation decision](decisions.md#shared-navigation-exception) assigns publication of generated HTML to Sharon.

## M1 acceptance and stage reconciliation — 2026-12-03

The approved M1 design, acceptance cases and implementation plan match their [pinned revision](https://github.com/SharonLanger/agent-playbook/tree/915e522853f1d61bc15c445398f77f3a06ed4409/designs/stages/04-agent-execution/m1-contracts-models). At the [#73 merge on main](https://github.com/SharonLanger/agent-playbook/commit/0cb2184ecf5ea2a71158321d48c54214394c1fae), the application tree matches the independently reviewed candidate `e62259bcb5ad418562152ee92bdd99effd33f0dd`. The [round-three report](https://github.com/SharonLanger/agent-playbook/blob/9787e1f860ea8837a746e97804e59d8eb6121d97/designs/stages/04-agent-execution/m1-contracts-models/reviews/round-03/orchestrator.md) records 96 focused tests, the positive and five negative Pyright checks, and 676 passing tests in each full gate. The exporter-only depth regression remains a coverage advisory.

The December 3 audit found that the stage still described C01, several data choices and the M2 lifecycle as open. Revision 53 reconciles those entries with the [accepted package](m1-contracts-models/README.md#milestone-status), records RU04 and clarifies the caller-visible D73 failure fixture in the [M2 entry](milestone-plan.md#s04m2--common-wrapper-and-deterministic-execution). Checks for this documentation revision cover Atlas freshness, Markdown targets and anchors, and byte identity of the three approved files and historical snapshots. No supported CLI command, configuration, dependency or installation procedure changes.

## Original planning verification

Date: 2026-11-14 · Scope: draft agent execution foundation planning package.

Repository baseline: `d12b5fc2867d3646b6fab2eb71f1447ff177d8c1`.
PR #43 inspected at `11bba581291c1b166973848ea8db6a9e2a142413`, draft and unmerged.

Evidence applies to this package's introducing commit on `docs/agent-execution-foundation-planning` and its rebuilt Atlas. The PR identifies that candidate SHA; the baseline above identifies the unchanged application revision.

## Revision 30 navigation check

D53 adds four shared navigation files to revision 29. The stage README, decision board, specification and milestone plan are Atlas source targets in Explorations. Sharon owns viewer regeneration. The previous check below describes the scope before D53.

## Revision 29 scope check — 2026-11-21

The branch incorporates main `5f0ac632bf0676c831a07c1189972d07dcc5ac7e` and retains the 12 existing Stage 04 documents. The comparison with that main revision is confined to this stage. Earlier Atlas builds, link counts and guard counts below belong to their recorded candidates. This reconciliation covers documentation only.

## Introducing-commit results (historical)

| Check | Observed result |
|---|---|
| Repository inputs | 57 source files needed for governing reads and Atlas were retrieved at the baseline and verified against their Git blob SHAs before edits. A scoped source snapshot was used; no application checkout/tests or personal examples were read. |
| Atlas generation | `python3 designs/atlas/build.py` completed successfully. |
| Atlas freshness and structure | `python3 designs/atlas/build.py --check` passed: references, hierarchy, guarded sources, sandbox boundary and generated output. Repeated after the final evidence/source update. |
| Markdown references | 138 relative links checked against the baseline Git tree plus proposed files; locally available target heading anchors checked. No broken relative targets found. External URLs were retained references, not a new live link/SDK audit. |
| Markdown structure | Fenced blocks balanced; active changed Markdown has no trailing whitespace. Original snapshot bytes were preserved, including their pre-existing formatting. |
| Record continuity | All previously present D/Q/P/H/B/R/F/C/A identifiers retained; D27–D32 and Q35–Q38 present; both active records at revision 13; all four stable milestone headings present. |
| History preservation | Revision-12 specification and decision board match their originals byte-for-byte. Original handover remains 21,973 bytes; SHA-256 `e7ba3023306b0dc32bb2c6fc679d83d53ab3149209c5e237e0e1367e8cbe3296`. |
| Scope/guards | 18 changed/new files, all under designs; registered guards plus register, roadmap and root/design instructions checked unchanged. No application code/tests/settings/dependencies, historical sandbox or roadmap edits. |
| Semantic review | Accepted ABC/callback choices retained; event schema and new detailed acceptance suggestions remain proposed; context/logging integration deferred without claiming D12 fulfilled; C01 and global sequencing Q37 remain visible. Boundary changes start Pending in the plan and cannot self-authorize. |

The scope/link/ID checks used a temporary validation script against the hash-checked source snapshot and repository inventory; no new application gate or CI was added. Atlas uses the unchanged repository builder and diagram bytes. Navigation/metadata gained a draft planning entry in Explorations; no new runtime capability was promoted to Current.

## Limits and next evidence

Application tests, type/lint/release gates, live Claude/Codex runs, SDK installations and Langfuse checks were not run because this PR changes only planning documents and Atlas navigation. Prior research findings retain their historical evidence, not a fresh parity claim. No browser interaction or diagram change was required; no new visual asset was authored.

This package is ready for planning review. It is not an implementation-ready locked milestone, user acceptance of detailed schemas, Stage 04 activation or approval to merge. Each later milestone needs its own reviewed design and revision-specific implementation evidence. Before merging parallel design PRs, reconcile shared navigation/catalog sources and regenerate Atlas instead of hand-merging generated HTML.

## Revision 14 documentation update

PR #45 must remain open and merge last, after all Stage 04 implementation is accepted and merged, with final reconciliation and explicit merge authorization. This update records D33/BC02 and D34; only the five event names/basic meanings are approved. Payloads, lifecycle ownership and delivery guarantees remain open.

Validation for this revision: Atlas regenerated and freshness checked; relative Markdown links, heading anchors, fenced blocks, record continuity and scope checked using the same scoped snapshot validator. Both active records are revision 14; D33/D34 and BC02 are present. Original revision-12 snapshots and guarded source files remain unchanged. No runtime implementation or application tests are included. The PR identifies the published candidate commit.

## Revision 15 field-design proposal

D35 records the requested reference-led direction; P12 remains proposed. Five initial event names are unchanged. This is within the existing M1 boundary, with no native/role implementation or context/logging scope expansion. Full active specification/decision-board and milestone-plan consistency reviewed. Atlas build/freshness and Markdown link/record/guard checks rerun for this update; source research is distinguished from runtime verification. PR #45 remains draft and merges last.

## Revision 16 field acceptance

D36 field acceptance and naming are reconciled across the specification, board, README and milestone checkpoint. Prior proposals/history remain preserved. Atlas build/freshness and relative-link/record/scope checks rerun. No runtime files or tests added; no native integration verified. PR #45 remains merge-last.

## Revision 17 representation and dispatch approval

D37/D38 and the approved reviewer match example are recorded consistently in the working specification, decision board, README and milestone checkpoint. Prior alternatives remain historical. Atlas build/freshness, relative links, records and unchanged guards are checked for this documentation-only candidate; no application tests or runtime implementation. Public app documentation is unaffected because executable behavior is unchanged. PR #45 remains draft and merges last.

## Revision 18 dependency-gate proposal

Read-only current-main roadmap/progress/context/governance evidence supports D39 and the pending BC03 matrix. No Stage 02/03 or global authority files are changed; no runtime verification is claimed. Working-record consistency, relative links, preserved history/guards and Atlas freshness are checked. PR #45 remains draft and merge-last; main reconciliation is not performed by this update.

## Revision 19 main integration and planning approval

Two-parent integration uses PR head b3af3dbf038fc4cd36c49f15909fe3b4fed8670c and main fefe4cc1065642b710a018ecb1088ececde852db. Compared with main, only the Stage 04 package and six existing navigation/progress/Atlas files differ. Exploration-index conflict keeps main's Stage 02 status and our Stage 04 link; catalog retains main state plus Stage 04 planning; generated HTML is rebuilt. Guarded authorities, other stages and all runtime/test/config blobs are unchanged from main. Scoped documentation/links/record checks and Atlas freshness are run; no runtime tests are needed or claimed for this source-preserving documentation update. PR #45 remains open/draft; stage/milestone implementation is not authorized.

## Revision 20 lifecycle approval

D42 records the accepted single-handler choice, harness lifecycle ownership on the normal path, and extensible empty start payload. The specification, board and readiness statements are reconciled; earlier checkpoints remain historical. No new native SDK research or runtime behavior is claimed. Atlas is regenerated and checked, with relative references, record continuity and unchanged guarded/history sources checked by the scoped validator. This update stays within M1/M2 boundaries; no detailed design lock, implementation or merge is authorized.

## Revision 21 handler failure approval

D43/D44 distinguish the approved MVP fail-fast behavior from deferred customization. No runtime, native research, context model or guarded authority changes. Atlas and scoped documentation checks validate references, continuity and unchanged guarded/history sources; no application tests are needed for this documentation-only update. Terminal delivery and remaining failure policies remain explicitly open.

## Revision 22 terminal-delivery approval

D45 closes the failed-handler terminal-notification question and preserves D42 normal delivery and D44 deferred customization. Atlas regeneration/freshness and scoped link/continuity/guard checks cover this documentation-only change. Runtime tests and native capability research are not claimed; no application or guarded baseline changes.

## Revision 23 adapter exception approval

D46 records propagation rather than blanket result conversion. Specification/board/readiness are reconciled within unchanged M1/M2 boundaries. Atlas and scoped documentation checks cover this documentation-only update; no native behavior, application tests or guarded changes are claimed.

## Revision 24 adapter terminal-delivery approval

D47 closes the healthy-handler notification question without changing normal result delivery or milestone boundaries. Atlas regeneration/freshness and scoped documentation reference/continuity/guard checks cover this documentation-only update. No runtime tests, native behavior verification, guarded changes or implementation lock are claimed.

## Revision 25 cleanup precedence approval

D48 records primary-error preservation and visible secondary cleanup evidence, independent of future logging. Atlas freshness and scoped documentation reference/continuity/guard checks cover the update. No runtime behavior verification, implementation lock or guarded changes are claimed.

## Revision 26 sequential delivery approval

D49 records sequential awaited delivery without changing the existing async signature or adding dual-mode support. Atlas regeneration/freshness and scoped documentation checks validate references, continuity and unchanged guarded/history sources. No runtime or native buffering guarantees are verified by this documentation update.

## Revision 27 hook-scope evaluation

P13/BC04 is pending, not accepted implementation scope. Primary-source documentation/types were inspected; no SDK or provider parity test ran. Atlas regeneration/freshness and scoped documentation checks cover references, continuity and unchanged guarded/history sources. No runtime or canonical changes.

## Revision 28 product-boundary assessment

D50/D51 are user-stated constraints/acceptance goals; P14 is an unapproved contract recommendation based on primary documentation and small interface examples. No code audit, adoption ranking, native parity or runtime behavior test claimed. Atlas and scoped documentation checks cover references/continuity/unchanged guards. Stage boundaries and BC04 pending status preserved; no guarded or application changes.

## D63 design record — 2026-12-02

PR #72 records the per-agent resolution decision in the board, specification and M1 design package. M1-T16 is a planned contract case. The fake run and native provider checks belong to later milestones. The Atlas freshness check reported a stale generated index both at parent `ea52ef03cbcba3cafde2c5eb6298be82938aff03` and after the documentation edit. Atlas navigation and milestone status did not change. D53 assigns HTML regeneration to Sharon.
