# S04.M3 originating design-session final review

**Verdict · 2026-12-14.** M3 passes review against the [approved design, test cases and plan](https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent). Sharon subsequently accepted M3 and authorized both merges. The [milestone status](../README.md#milestone-status) records the outcome.

| Revision | Evidence |
|---|---|
| Implementation base | [`4a199732`](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69) on `main` |
| Reviewed code and tests | [`07959775`](https://github.com/SharonLanger/agent-playbook/commit/0795977556d1d1c734878c14224169c21e077980), assessed by both independent reviewers in round 1 and by the originating design session |
| Published head of [#78](https://github.com/SharonLanger/agent-playbook/pull/78) | [`44e8c284`](https://github.com/SharonLanger/agent-playbook/commit/44e8c284fd3fe45e51d5bfed967655a3a48cbc6d). The [candidate-to-head comparison](https://github.com/SharonLanger/agent-playbook/compare/0795977556d1d1c734878c14224169c21e077980...44e8c284fd3fe45e51d5bfed967655a3a48cbc6d) adds only five review records. |

## Contract and test coverage

Reviewed the actual [base-to-candidate diff](https://github.com/SharonLanger/agent-playbook/compare/4a199732bca8760d04185aa80866bccf620c8f69...0795977556d1d1c734878c14224169c21e077980), including the CLI guide and the assertions in the three changed test modules, against the pinned [six acceptance cases](https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent/test-cases.md). The shared Agent ABC, request/result, harness, mapper, CI workflow and Langfuse test are untouched.

| Cases | Source and assertions checked |
|---|---|
| M3-T01/T02 | The role delegates directly with the supplied request and its bound callback. The handler renders five event types and flushes the optional stream. Tests assert event order, return/finish identity, quiet output and the disconnect prefix and CLI exit. |
| M3-T03/T04 | Reuse with a different denial policy produces the adapter's returned failure. An alternate adapter receives the original request and its result reaches the same caller by identity, including final text. Its non-file tool with missing ID/path is rendered correctly. |
| M3-T05/T06 | Only the fake waits, between the awaited call delivery and the result. Normal and denied results, zero and fractional delay, invalid CLI/constructor inputs, and cancellation/cleanup are covered. The synchronized cancellation test observes the exact delivered prefix and session release. |

The [implementation evidence](https://github.com/SharonLanger/agent-playbook/blob/44e8c284fd3fe45e51d5bfed967655a3a48cbc6d/designs/stages/04-agent-execution/m3-demo-agent/reviews/round-01/orchestrator.md) and [test mapping](https://github.com/SharonLanger/agent-playbook/blob/44e8c284fd3fe45e51d5bfed967655a3a48cbc6d/designs/stages/04-agent-execution/m3-demo-agent/reviews/round-01/test-gap.md) distinguish automated checks, observed command output and installed-wheel verification. Both original reviewers passed the same candidate. The zero-delay advisory M3-TG-01 is nonblocking. An independent call-count probe during final review verified that an omitted or explicit zero delay makes zero calls to the sleeper, including unawaited calls.

## Independent verification on the candidate

- Linux, CPython 3.13.5. The combined `tests/agents tests/execution` run passed 259 tests. The initial isolated environment lacked Pyright for an existing static-contract test (258 passed, 1 setup-related failure). Installing the pinned Pyright 1.1.407 and rerunning the same suite produced 259 passes. `git diff --check` and the repository Atlas freshness check passed.
- Ran the module from the candidate source with the default arguments, `--delay 15`, and `--disconnect`. Observed exit codes 0, 0 and 1. The paced call appeared at 0.07 s, the first result and second call at 15.08 s, and the final result and finish at 30.10 s. On disconnect the first result was visible and no second call or finish appeared.
- Built a fresh wheel with uv 0.13.6, installed it into a fresh virtual environment, and ran its isolated Python outside the checkout. Confirmed the role loaded from that environment's `site-packages`, the seven-line successful transcript and exit 0. This focused smoke installed the wheel without dependencies. The implementation team's separate release check exercised the full locked installation.

- The full source quality gate (`app/.venv/bin/agent-playbook check`, locked dependencies, uv 0.13.6) passed Pyright, both Ruff checks and **839 tests** on the candidate in a clean source checkout. The first full run inherited a SOCKS proxy in the review environment and failed in unrelated Langfuse/tracing tests (5 failed, 809 passed, 25 errors). The retry used loopback-only access, a fresh XDG data directory and no inherited OTEL sampler overrides. It passed 839 tests in 74.44 s. The working tree remained clean.

## Hosted checks and prior failure

The [published-head macOS job](https://github.com/SharonLanger/agent-playbook/actions/runs/49298446078/job/151684020087) passed at `44e8c284fd3fe45e51d5bfed967655a3a48cbc6d`. I checked the terminal job log: 839 tests passed, the wheel built and its clean installed-release verification passed. This resolves the queued check in the implementation handoff.


The [candidate macOS run](https://github.com/SharonLanger/agent-playbook/actions/runs/49297273531) failed with 838 passes and one failure at [test_langfuse_manage.py line 603](https://github.com/SharonLanger/agent-playbook/blob/0795977556d1d1c734878c14224169c21e077980/app/tests/tooling/test_langfuse_manage.py#L603). The synthetic Docker child flushes its final readiness line before writing the PID file; the test can react to the line and interrupt the child during the write. The hosted traceback shows an empty string passed to `int`. The fixture and its consumer are identical on the base and published head. The implementation reports also preserve a Linux release failure at that line and the successful clean retry.

**Follow-up outside M3.** Publish the synthetic child PID before flushing the log line that signals readiness. A later change to the fixture can verify both child cleanup and masking deterministically. This confirmed pre-existing test race still exists even though the published head passed. There are no required M3 changes. [Implementation PR #78](https://github.com/SharonLanger/agent-playbook/pull/78) merged into `main` at [9f95ad5b](https://github.com/SharonLanger/agent-playbook/commit/9f95ad5b7bf4bba84a4fc5ed968f8cc7f8c63fb5).
