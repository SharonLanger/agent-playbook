# Round 01 disposition

Author role — orchestrator, session-fixed GPT-6-based Codex. The session exposes no exact variant or reasoning-effort selector for this role. The coder and both independent reviewers used GPT-6.2 Sol High.

Candidate — `dd7f54466545f36fc8ae5bba328ad05200131ccd` on `stage-04-m2-fake-execution`. Both reviewers examined this same candidate.

## Disposition

Design drift and test gaps returned **CHANGES REQUIRED**. Round 02 is authorized for the same pinned contract. Both reviewers must evaluate the next frozen code/test SHA.

| Finding | Round 01 disposition |
|---|---|
| DD01 · medium | Route required fix to the coder. Reject embedded NUL in explicit fake file-tool scopes before lexical normalization, preserving the M1 error and declaration diagnostics. |
| DD02 · medium | Route required fix to the coder. Treat an action resolving to the prepared working directory as an unusable file target with ordinary failed tool and default failed execution results. |
| DD03 · advisory | Record the internally inconsistent virtual-tree scenario in [F01](../../follow-ups.md). GPT-6.2 Astra High reviewed the two pinned design alternatives. Consistent fixture paths remain lexical. |
| TG01 · medium | Route required test strengthening to the coder. Assert full consumed binding groups for overlapping invocations. The independent mutation retained the current run's first binding and appended an earlier run's binding. All 194 execution tests previously passed. |
| TG02 · medium | Route required test strengthening to the coder. Change the controlled process directory before or inside resolution, then assert the binding uses the earlier invocation-start base. The independent mutation used the process directory after each resolve and passed the original suite. |

## Local evidence on the candidate

| Check | Result |
|---|---|
| From `app/`, `.venv/bin/python -m pytest -q tests/execution` | 194 passed, including 98 M2 cases. The separate [test-gap review](test-gap.md) documents where green tests provided insufficient evidence. |
| From `app/`, `XDG_DATA_HOME=/workspace/scratch/s04-coder-xdg-data .venv/bin/agent-playbook check` | All four gates passed, 774 tests. The first restricted attempt failed at collection due to CrewAI's read-only home paths. The approved outside-sandbox retry used writable task-local XDG data. See [implementation report](implementation.md). |
| From root, `python3 designs/atlas/build.py --check` | Pass, on base and candidate. |
| From `app/`, `.venv/bin/python tooling/release.py --output /workspace/scratch/s04-verification/round-01.kmKC7s5D/release` | Pass. Fresh output directory, pinned uv on PATH, task-local uv cache and XDG data, approved outside-sandbox execution. The clean release repeated the four-gate check with 774 tests and verified all provisioned offline workflows, installed source identity and zero Python socket/DNS attempts. Wheel SHA-256 `3aa93e9122fe9b25add5b07867f7b7380386e500fd369a6575304040e0113c11`. |
| From `/workspace/scratch/s04-verification/round-01.kmKC7s5D`, `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-wheel.py dd7f54466545f36fc8ae5bba328ad05200131ccd` | Pass. One virtual default read produced the exact start, introductory text, call, successful matched result, finish sequence. The finish payload had caller-result identity. The harness, fake and mapper resolved to `release/venv/lib/python3.13/site-packages/agent_playbook/execution/harness.py`, `release/venv/lib/python3.13/site-packages/agent_playbook/execution/adapters/fake.py`, and `release/venv/lib/python3.13/site-packages/agent_playbook/execution/adapters/fake_mapper.py` respectively, relative to that external working directory. |

Python was CPython 3.13.5. Dependencies were synchronized with `uv sync --locked --python 3.13.5` using uv 0.13.6. [Hosted PR quality for this candidate](https://github.com/SharonLanger/agent-playbook/actions/runs/48771868660) is separate from local verification.

The pinned design, test plan and decision boards carry the contract. The permanent reports preserve findings for this candidate even after corrections. No changes to guarded files or frozen design are authorized.
