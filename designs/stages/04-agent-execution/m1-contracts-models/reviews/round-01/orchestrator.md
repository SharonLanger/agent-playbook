# Round 01 orchestrator disposition

- Author role: Orchestrator, session-fixed GPT-6 Codex. Exact model ID and reasoning effort were not exposed.
- Reviewed candidate: `04c8363bbb6bfcb6be70bec904476ac02c5318a2`.
- Scope: same frozen candidate for both independent reviews, all approved M1 paths and tests.
- Disposition: CHANGES REQUIRED. Authorized one correction pass and a second review on a new frozen commit.

| Finding | Severity | Correction assigned |
|---|---|---|
| M1-DD-01 | Medium | Reject unsupported JSON scalar and string-key subclass objects whose aliases can carry mutable metadata. Preserve the validated JSON payload contract and add regression assertions for both constructors. |
| S04M1-TG-01 | Medium | Distinguish `text` and `text_id` in direct and multi-invalid constructor diagnostics. |
| S04M1-TG-02 | Medium | Attempt addition, replacement and deletion on both root payload mappings and verify unchanged exports. |
| S04M1-TG-03 | Low | Assert the exact event and result status vocabularies. |
| S04M1-TG-04 | Low | Test the incompatible override directly against the public generic adapter ABC. |

Both reviewers recorded CHANGES REQUIRED. Passing gates on candidate 01 do not resolve the findings. [Design review](design-drift.md) · [Test review and acceptance map](test-gap.md)

## Candidate-focused verification

- From the repository root, `python3 designs/atlas/build.py --check` exited 0. The base also passed.
- From the repository root, `git diff --check d17972e4b7f40e9a1e0fbf23afe02c874c2a12b7 HEAD` exited 0.
- From `app/`, `.venv/bin/python -m pytest -q tests/execution` passed all 86 cases with no failures or skips.
- From `app/`, `.venv/bin/python -m pytest -q tests/execution/test_contracts.py::test_t02_static_contract_diagnostics --basetemp /tmp/s04m1-evidence/type-run-01` passed. This test writes strict fixtures outside normal source collection and checks exit codes, diagnostic source file, and exact line/rule pairs.
- From `app/`, `.venv/bin/python -m pyright --outputjson --pythonpath "$PWD/.venv/bin/python" /tmp/s04m1-evidence/type-run-01/test_t02_static_contract_diagn0/valid_s04_m1_contract.py` exited 0 with zero diagnostics.
- From `app/`, `.venv/bin/python -m pyright --outputjson --pythonpath "$PWD/.venv/bin/python" /tmp/s04m1-evidence/type-run-01/test_t02_static_contract_diagn0/invalid_s04_m1_contract.py` exited 1 as expected. Pyright 1.1.407 produced five errors at one-based fixture lines 41 (positional callback), 42 (`resolved_tools` call argument), 43 (synchronous callback), 46 (wrong mapper return), and 50 (adapter override requiring `resolved_tools`). No other diagnostics.

## Full gate and release

Ran from `app/` on the clean candidate with writable per-user storage. The same Linux XDG storage overrides were used for main and the candidate.

```sh
export UV_CACHE_DIR=/tmp/s04m1-uv-cache XDG_DATA_HOME=/tmp/s04m1-xdg-data XDG_CACHE_HOME=/tmp/s04m1-xdg-cache XDG_CONFIG_HOME=/tmp/s04m1-xdg-config
.venv/bin/agent-playbook check
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python tooling/release.py --output /tmp/s04m1-release-round-01
```

- Full application check exited 0. Pyright zero diagnostics, Ruff lint and formatting passed, and 666 tests passed.
- Release check exited 0. Its own full gate also passed all 666 tests. The script built and installed the candidate wheel, verified dependency consistency and installed workflow and CLI behavior, and observed zero Python socket/DNS attempts. Installed metadata reported `agent-playbook 0.2.0 (source: 04c8363bbb6bfcb6be70bec904476ac02c5318a2)`. Wheel SHA-256: `82fe6135e246cd82a7d60230ad3e959147e9e15df033fff3a771814df8891ee6`.
