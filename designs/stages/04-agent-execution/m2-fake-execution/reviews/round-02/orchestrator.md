# Round 02 disposition

Author role — orchestrator, session-fixed GPT-6-based Codex. Coder and both independent reviewers used GPT-6.2 Sol High.

Candidate — `99b380d1c857a415d3e9312f498d81847c4bfc6d`. Both reviewers examined the same frozen SHA.

## Findings

Design drift was **CHANGES REQUIRED**. Test gaps was **PASS**. The last permitted round is limited to DD04 and its regression test.

- DD01 and DD02 closed. The fake rejects malformed explicit scopes before normalization and rejects file targets that resolve to the known invocation directory or its ancestors.
- TG01 and TG02 closed. Tests inspect the full binding groups and change the controlled cwd during resolution. Both independent negative controls detected the corresponding injected regression.
- DD03 remains an advisory tracked as [F01](../../follow-ups.md).
- DD04 remains open for round 03. A malformed explicit working directory with an embedded NUL can lose the offending component when `abspath` normalizes a following `..`. This makes default recursive scopes use a different root and can turn a denied virtual edit into a simulated success. Validate the original value at the fake invocation boundary before normalization, resolution or startup. Record a descriptive `ValueError` without changing the shared M1 type.

## Local evidence

- From `app/`, `.venv/bin/python -m pytest -q tests/execution` passed 199 cases. The independent test review confirmed 103 M2 cases and focused strict Pyright. The new test regressions for DD01/DD02 failed when run against the prior runtime in memory.
- From `app/`, `XDG_DATA_HOME=/workspace/scratch/s04-verification/check-share .venv/bin/agent-playbook check` passed all four gates, including 779 tests, with approved outside-sandbox execution for the existing CrewAI initializer. CPython 3.13.5 and locked uv 0.13.6 were used.
- From root, `python3 designs/atlas/build.py --check` passed.
- From `app/`, `.venv/bin/python tooling/release.py --output /workspace/scratch/s04-verification/round-02.rIqwcYkr/release` passed with pinned uv on PATH, task-local uv cache and XDG data, and approved outside-sandbox execution. The clean release repeated the four-gate check with 779 tests and verified its installed source identity, installed workflows and zero Python socket/DNS attempts. Wheel SHA-256 `5e8faa3231334554aac00f3b3a1823f71329740fa0d28abbc81ec2b58c9aef75`.
- From `/workspace/scratch/s04-verification/round-02.rIqwcYkr`, `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-wheel.py 99b380d1c857a415d3e9312f498d81847c4bfc6d` passed. It confirmed exact one-read events and finish/caller result identity. From that directory the resolved origins are `release/venv/lib/python3.13/site-packages/agent_playbook/execution/harness.py`, `release/venv/lib/python3.13/site-packages/agent_playbook/execution/adapters/fake.py` and `release/venv/lib/python3.13/site-packages/agent_playbook/execution/adapters/fake_mapper.py`.

The round 02 commit remained local during this review. The earlier [round 01 hosted PR quality run](https://github.com/SharonLanger/agent-playbook/actions/runs/48771868660) passed for its own published SHA.
