# Round 03 disposition

Author role — orchestrator, session-fixed GPT-6-based Codex. The exact session model variant and effort are unavailable. Both reviewers and the coder used GPT-6.2 Sol High, and the virtual-path advisory used GPT-6.2 Astra High.

Candidate — `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231`. [Design drift](design-drift.md) and [test gaps](test-gap.md) independently returned **PASS** on that same SHA. All three authorized rounds were used.

- DD01, DD02, TG01 and TG02 were closed in round 02 and rechecked. DD04 was closed in round 03. Independent negative controls caught the prior behavior and a synthetic rejection deferred until after preparation.
- DD03 remains advisory [F01](../../follow-ups.md). It concerns conflicting virtual fixture paths whose kind is unspecified. Simulated permissions and clean local delivery are within M2. Real filesystem behavior and native provider enforcement belong to Stage 05.
- The base SHA `dec79885519f3e362f309307113fb7b4b91bbc24` contains merged M1. The candidate reuses M1 and adds its three modules in the approved paths. It changes no shared contracts, guarded files, public commands, dependencies or CI. Package responsibility notes describe the supported internal surface. The M2 reviews are the pending milestone status record. Project-wide progress and the Atlas Current view track their existing accepted baseline while #76 is a draft.
- Public documentation impact is internal only. The candidate adds no supported CLI command, workflow, configuration setting, installation step or user-facing output.

## Local verification

All checks below ran on the frozen candidate using CPython 3.13.5 and `uv sync --locked --python 3.13.5` with uv 0.13.6.

| Location and command | Observed result |
|---|---|
| `app/` · `.venv/bin/python -m pytest -q tests/execution` | **201 passed** in 2.57s. Independent review confirmed 105 M2 cases and every pinned T01–T09 subcase, including SV01–SV04 and M1 follow-through. Zero failures or skips in the execution run. |
| `app/` · `XDG_DATA_HOME=/workspace/scratch/s04-verification/check-share .venv/bin/agent-playbook check` | **4/4 gates passed**. Strict Pyright, Ruff lint and format, and pytest with **781 passed** in 86.31s. Approved outside-sandbox run accommodated existing CrewAI home paths. Earlier collection failures are retained in the [round 01 implementation report](../round-01/implementation.md). |
| Repository root · `python3 designs/atlas/build.py --check` | **PASS** at the main base and final candidate. The viewer difference on the staged design branch belongs to that branch. |
| `app/` · `.venv/bin/python tooling/release.py --output /workspace/scratch/s04-verification/round-03.jfuE1bTK/release` | **PASS**. Fresh output, pinned uv on PATH, `UV_CACHE_DIR=/workspace/scratch/s04-uv-cache`, `XDG_DATA_HOME=/workspace/scratch/s04-verification/release-share` and approved outside-sandbox execution. The release repeated the full gate with **781 passed**, installed hashed locked requirements and the built wheel in a fresh environment, verified the console and source revision, exercised offline workflows and observed zero Python socket/DNS attempts. |
| `/workspace/scratch/s04-verification/round-03.jfuE1bTK` · `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-wheel.py 4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231` | **PASS**. Ran from outside the checkout. The installed harness, fake and mapper all resolved within the clean wheel environment. The one-read transcript and result identity matched the approved contract. |

Wheel `agent_playbook-0.2.0-py3-none-any.whl` · SHA-256 `daad81c673a4dbf8e0dcd6826de75ff482e0830c47cd9fb775e813faf77a2a07` · release manifest `verified: true`.

Resolved origins from the isolated interpreter:

- `/workspace/scratch/s04-verification/round-03.jfuE1bTK/release/venv/lib/python3.13/site-packages/agent_playbook/execution/harness.py`
- `/workspace/scratch/s04-verification/round-03.jfuE1bTK/release/venv/lib/python3.13/site-packages/agent_playbook/execution/adapters/fake.py`
- `/workspace/scratch/s04-verification/round-03.jfuE1bTK/release/venv/lib/python3.13/site-packages/agent_playbook/execution/adapters/fake_mapper.py`

The [draft PR](https://github.com/SharonLanger/agent-playbook/pull/76) records the published head SHA and its separate hosted quality result. Its final post-candidate delta is the round 03 review reports and review status. Designer and Sharon final review and explicit merge authorization are separate gates.

## Installed-wheel smoke source

Executed with the installed interpreter in isolated mode and the tested commit as the script argument, from the fresh directory outside the checkout.

```python
import asyncio
import sys
from pathlib import Path

from agent_playbook._build_info import SOURCE_COMMIT
from agent_playbook.execution import harness
from agent_playbook.execution.adapters import fake, fake_mapper
from agent_playbook.execution.events import (
    ExecutionFinished,
    ExecutionStarted,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
)
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionStatus

assert sys.flags.isolated
assert SOURCE_COMMIT == sys.argv[1]
site_packages = (Path(sys.prefix) / "lib" / "python3.13" / "site-packages").resolve()
for module in (harness, fake, fake_mapper):
    origin = Path(module.__file__).resolve()
    assert origin.is_relative_to(site_packages), origin
    print(f"{module.__name__} = {origin}")

events = []


async def record(event):
    events.append(event)


result = asyncio.run(
    harness.Harness(fake.FakeAdapter(actions=[fake.FakeAction("read_file")])).run(
        ExecutionRequest("Read the simulated example."),
        on_event=record,
    )
)
assert [type(event) for event in events] == [
    ExecutionStarted,
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ExecutionFinished,
]
start, text, call, outcome, finish = events
assert (text.text_id, text.text) == ("text-1", "Starting the scripted actions.")
assert (call.tool_call_id, call.tool_name, dict(call.input)) == (
    "call-1", "read_file", {"path": "docs/example.md"}
)
assert (outcome.tool_call_id, outcome.status, outcome.output) == (
    call.tool_call_id, ToolStatus.SUCCEEDED, "read_file completed"
)
assert result.status is ExecutionStatus.COMPLETED
assert result.final_text is None and result.error is None
assert finish.result is result
assert not Path("docs/example.md").exists()
print(f"PASS {SOURCE_COMMIT}: installed one-read transcript and finish/caller identity")
```
