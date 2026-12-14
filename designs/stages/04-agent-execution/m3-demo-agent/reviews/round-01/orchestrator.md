# Round 01 disposition

The implementation orchestrator used session-fixed GPT-6-based Codex. The exact variant and effort were unavailable. The coder and both independent reviewers used `gpt-6.2-sol` at High. No advisor was needed.

Frozen candidate `0795977556d1d1c734878c14224169c21e077980`. Base `4a199732bca8760d04185aa80866bccf620c8f69`. The implementation branch targets `main` in [draft PR #78](https://github.com/SharonLanger/agent-playbook/pull/78).

## Scope and principle review

Q33, Q34 and Q36 govern the request and result boundary, live event presentation, and adapter pacing. The role subclasses the existing Agent and delegates to the harness. Source review confirmed that the command alone assembles the fake and that pacing uses a single await in the fake action loop. The five shared events, shared settings/request/result types, existing harness, and mapper retain their contracts. The code depends only on existing execution types and the standard library, and its CLI guide explains virtual paths, optional pacing and controlled failure. No project files, secrets, new service settings, providers, CrewAI integration, telemetry, or personal examples are involved in the demo. Tests and wheel inputs respect the sandbox boundary.

The [Stage 04 research](https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/research/README.md) and [earlier agent-execution exploration](https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/designs/explorations/agent-execution/README.md) informed existing callback and adapter boundaries. This implementation follows the concrete choices in the approved milestone and stage boards. No guarded file amendments were applied. Branch evidence lives with the milestone. Public documentation is in `app/docs/cli.md`. The design PRs retain the controlling approved material and canonical milestone index, and the Atlas continues to represent merged implementation and separately indexed explorations.

## Verification environment and attempts

Linux x86_64, CPython 3.13.5, uv 0.13.6 and pytest 8.4.2. Fresh `uv sync --locked --python 3.13.5` from `app/` exited 0. The shell’s original uv was 0.13.9; the pinned uv was installed in a separate tools environment and used on PATH. The first sandboxed Git clone could not connect to the inherited proxy. The authorized retry succeeded, and `git fetch origin main` confirmed the exact base with no intervening commit. An initial uv environment probe also hit the default read-only cache; setting a writable `UV_CACHE_DIR` resolved that setup issue. The coder fixed the initial preflight type-check error described in the [implementation report](implementation.md) before the candidate was frozen. The first hosted status query requested an unsupported `gh pr view` JSON field. The corrected query retrieved the Actions job.

Commands below were run on the committed candidate. The full gate and clean release ran with approved Cloud execution and separate writable `XDG_DATA_HOME` directories. The release used fresh output outside the checkout. The smoke used the installed wheel’s interpreter with Python isolation enabled.

| Directory and exact command | Observed result |
|---|---|
| `app/` · `.venv/bin/python -m pytest -vv -p no:cacheprovider tests/agents tests/execution/test_fake_adapter.py -k m3` | Exit 0, 28 passed, 39 deselected (M2 nodes). |
| `app/` · `.venv/bin/python -m pytest -q -p no:cacheprovider tests/execution/test_harness.py tests/execution/test_fake_adapter.py tests/execution/test_fake_mapper.py tests/execution/test_fake_preparation.py -k 'not m3'` | Exit 0, 135 existing M2 cases passed, 12 new M3 cases deselected. |
| `app/` · `.venv/bin/python -m pytest -q -p no:cacheprovider tests/execution` | Exit 0, 243 passed in 2.90 seconds. |
| Repository root · `/usr/bin/python3.13 designs/atlas/build.py --check` | Exit 0, references, hierarchy, guards, sandbox boundary and freshness PASS. |
| `app/` · `.venv/bin/agent-playbook check` | Exit 0. Pyright 0 errors/warnings/informations, Ruff lint PASS, Ruff formatting PASS (162 files), pytest 839 passed in 130.74 seconds. |
| `app/` · `.venv/bin/python tooling/release.py --output /workspace/scratch/s04-m3-evidence/0795977556d1d1c734878c14224169c21e077980/release` | First attempt exited 1 during the embedded quality gate before a wheel was built. The existing `tests/tooling/test_langfuse_manage.py::test_follow_reverifies_replacements_and_masks_both_docker_streams` read an empty synthetic Docker PID file and raised `ValueError` at line 603. Pytest reported 838 passed and 1 failed. The test subprocess flushes its log marker before writing the PID file, which permits the test to read that file during the write. The standalone quality run completed with all 839 passed. The release was retried alone from the same candidate with a new output directory. |
| `app/` · `.venv/bin/python tooling/release.py --output /workspace/scratch/s04-m3-evidence/0795977556d1d1c734878c14224169c21e077980/release-retry` | Exit 0. The full gate passed again with 839 tests in 121.43 seconds. Built the wheel, verified hashes, installed locked requirements and the wheel in a fresh venv, and passed compatibility, installed CLI/source, offline workflow and checkout-only command checks. Runtime verification recorded zero Python socket/DNS attempts. |
| Outside the checkout · `/workspace/scratch/s04-m3-evidence/0795977556d1d1c734878c14224169c21e077980/release-retry/venv/bin/python -I -m agent_playbook.agents.demo` | Exit 0. The default seven-line transcript matched exactly and stderr was empty. A smoke wrapper used the same isolated interpreter to confirm the demo package path was under wheel `site-packages` and its embedded source SHA was the frozen candidate. |

The verified wheel was `agent_playbook-0.2.0-py3-none-any.whl` with SHA-256 `634891d2113be7f34226886759c52b93d83c81e75cbbf455eed8bf5587d46c3f`. The release manifest recorded `verified: true`.

## Manual demonstrations

The commands ran from the repository root on the frozen candidate. A subprocess reader timestamped each line on receipt. The accepted 30-second run was observed live, and the automated timing cases instead substituted the fake’s wait.

```text
+ uv run --project app python -m agent_playbook.agents.demo
  0.18s  DemoAgent started
  0.18s  Starting the scripted actions.
  0.18s  call-1  read_file docs/intro.md
  0.18s  call-1  succeeded
  0.18s  call-2  read_file docs/setup.md
  0.18s  call-2  succeeded
  0.18s  Finished  completed
exit 0, elapsed 0.20s

+ uv run --project app python -m agent_playbook.agents.demo --delay 15
  0.12s  DemoAgent started
  0.12s  Starting the scripted actions.
  0.12s  call-1  read_file docs/intro.md
 15.13s  call-1  succeeded
 15.13s  call-2  read_file docs/setup.md
 30.15s  call-2  succeeded
 30.15s  Finished  completed
exit 0, elapsed 30.17s

+ uv run --project app python -m agent_playbook.agents.demo --disconnect
  0.13s  DemoAgent started
  0.13s  Starting the scripted actions.
  0.13s  call-1  read_file docs/intro.md
  0.13s  call-1  succeeded
  0.13s  DemoAgent failed: Fake session disconnected after 1 actions
exit 1, elapsed 0.15s


```

## Hosted verification and disposition

The candidate's hosted [macOS PR quality run](https://github.com/SharonLanger/agent-playbook/actions/runs/49297273531) failed in the release step. Dependency sync and Atlas succeeded. Pyright and both Ruff checks passed. The existing Langfuse tooling test hit the same empty PID-file race as the first Linux release attempt, with 838 tests passed and one failed. The hosted run exited 1 before building its wheel. The published evidence head triggers its own check. Its terminal status is tracked in the PR and final handoff.

Both independent reviewers returned **PASS** at `0795977556d1d1c734878c14224169c21e077980`. [Design drift](design-drift.md) found no deviations. The [test-gap review](test-gap.md) mapped 55 assertions across all 28 M3 nodes and recorded advisory M3-TG-01. The zero-delay tests detect awaited sleep. Inspection confirms the adapter also skips creating the sleep awaitable for zero. No code/test correction was required, so the round ended after the first candidate. The separate evidence commit adds only this status and the four review records. Final design review and Sharon's acceptance remain pending. No merge is authorized.
