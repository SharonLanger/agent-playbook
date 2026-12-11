# Round 05 disposition

Author role — orchestrator, session-fixed GPT-6-based Codex. The exact session model variant and effort are unavailable. The coder and both independent reviewers used GPT-6.2 Sol High. No new Astra consultation was needed.

Candidate — `d4347d072229be22445ea3ae3bb152fbae491478`. The [design-drift](design-drift.md) and [test-gap](test-gap.md) reviewers independently returned **PASS** on that same SHA. Sharon authorized round 05 and a conditional round 06 in the [continuation message](../status.md#folder-permission-correction-authorization). Round 06 was unused.

## Findings and evidence

- **DD06 closed.** Normalizing a scope now retains its explicit directory evidence within that invocation. A file action still emits its original call and matching failed result when the target aliases a known folder. A failed default scenario finishes normally with that exact caller result. Descendant files, including `docs/LICENSE` and the normalized `docs/sub/../guide.md`, still work within `docs/`. The normalized escape fails, and explicitly scoped extensionless `README` succeeds.
- The coder reproduced nine failed regression assertions before touching runtime code. The independent test reviewer reproduced them against the round 04 runtime in memory. Each failed at the tool status assertion with `SUCCEEDED` where `FAILED` was expected. A separate probe of the round 04 installed wheel also failed at the first expected directory-alias assertion, with its source revision confirmed by the wheel metadata.
- A nested explicit directory establishes its lexical parent directories, consistent with DD02's known-directory ancestry rule. Directory evidence from availability, approval and denial stays within the invocation and carries no authorization. Both reviewers confirmed extensionless-file behavior and separation between overlapping runs. F01 remains advisory for the design owner.
- Broad availability, narrower edit approval and a matching denial preserve the denied result and permit the allowed sibling. The two denial variants failed at the exact denied-edit status assertion under an isolated denial bypass, including the case with extra exact grants. Independent review also injected a directory-evidence leak across sessions and observed the overlap test catch the wrong outcome. The faults were process-local. The [test report](test-gap.md) records the public assertions and negative controls.
- Review started from published head `d34db6e5992dfa3ad32c4250fd96851f5c1e2856`, whose application tree matched `27b578cea66e4426882ec400b31891550e821e37`. Main was verified at `dec79885519f3e362f309307113fb7b4b91bbc24`. Round 05 changes the fake adapter and two acceptance-test modules. All prior round records, the frozen contract and M1 are intact. No guarded amendments or public-documentation changes. The originating design session owns guarded registration on #74.

## Local verification

The frozen candidate ran on CPython 3.13.5 and the existing locked environment installed with uv 0.13.6.

| Location and command | Observed result |
|---|---|
| `app/` · `.venv/bin/python -m pytest -q tests/execution` | **231 passed** in 2.45s. Independent review confirmed 135 M2 cases and 30 targeted new and retained scope cases. |
| `app/` · `XDG_DATA_HOME=/workspace/scratch/s04-verification/check-share .venv/bin/agent-playbook check` | **4/4 gates passed**. Pyright, Ruff lint, Ruff format and **811 tests** in 91.72s. Approved outside-sandbox execution accommodated existing CrewAI home paths. |
| Repository root · `python3 designs/atlas/build.py --check` | **PASS** on the prior published head, candidate and final report-only descendant. |
| `app/` · `.venv/bin/python tooling/release.py --output /workspace/scratch/s04-verification/round-05.wcnXAheo/release` | **PASS**. Fresh output, pinned uv on PATH, `UV_CACHE_DIR=/workspace/scratch/s04-uv-cache`, `XDG_DATA_HOME=/workspace/scratch/s04-verification/release-share` and approved outside-sandbox execution. The release repeated the full gate with 811 tests, verified the source revision, installed hashed locked requirements and the built wheel, and observed zero Python socket/DNS attempts. |
| `/workspace/scratch/s04-verification/round-05.wcnXAheo` · `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-wheel.py d4347d072229be22445ea3ae3bb152fbae491478` | **PASS** outside the checkout. The original read transcript and finish/caller result identity passed. See the [original smoke source](../round-03/orchestrator.md#installed-wheel-smoke-source). |
| Same directory · `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-directory-wheel.py d4347d072229be22445ea3ae3bb152fbae491478` | **PASS**. All nine round 04 action-marker cases and both scope controls passed. See the [round 04 smoke source](../round-04/orchestrator.md#installed-directory-target-smoke-source). |
| Same directory · `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-folder-scope-wheel.py d4347d072229be22445ea3ae3bb152fbae491478` | **PASS**. The installed wheel passed 21 cases including nine directory-alias failures, legal extensionless and normalized descendants, scope escapes, and exact extensionless-file grants. All paths had matching observations and finish/caller identity. |

Wheel `agent_playbook-0.2.0-py3-none-any.whl` · SHA-256 `5f20a1f292fd8f259ba9151985bb7104f718b9e1b279b0026d5488946622bad4` · manifest `verified: true`.

All three smoke commands verified module origins under `/workspace/scratch/s04-verification/round-05.wcnXAheo/release/venv/lib/python3.13/site-packages/`:

- `agent_playbook/execution/harness.py`
- `agent_playbook/execution/adapters/fake.py`
- `agent_playbook/execution/adapters/fake_mapper.py`

[Draft PR #76](https://github.com/SharonLanger/agent-playbook/pull/76) records the exact published head, comparison and hosted quality outcome. The post-candidate commit adds only permanent round 05 review evidence and status. Sharon and the originating design session retain final acceptance and merge decisions.

## Installed folder-scope smoke source

Run with the installed interpreter in isolated mode from outside the checkout. Pass the tested commit as the script argument.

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
from agent_playbook.execution.permissions import PermissionSettings
from agent_playbook.execution.request import ExecutionRequest
from agent_playbook.execution.result import ExecutionStatus
from agent_playbook.execution.settings import ExecutionSettings
from agent_playbook.execution.system_settings import SystemSettings
from agent_playbook.execution.tool_settings import ToolRequest, ToolSettings

assert sys.flags.isolated and SOURCE_COMMIT == sys.argv[1]
site_packages = (Path(sys.prefix) / "lib/python3.13/site-packages").resolve()
for module in (harness, fake, fake_mapper):
    origin = Path(module.__file__).resolve()
    assert origin.is_relative_to(site_packages), origin
    print(f"{module.__name__} = {origin}")

extras = {
    "read_file": {},
    "edit_file": {"old": "before", "new": "after"},
    "write_file": {"content": "example"},
}


async def run_case(tool, scope, target, expected):
    declaration = ToolRequest(tool, (scope,))
    request = ExecutionRequest(
        "Verify virtual folder-scope behavior in the installed wheel.",
        ExecutionSettings(
            system=SystemSettings(working_directory="/repo"),
            tools=ToolSettings(available=(declaration,)),
            permissions=PermissionSettings(
                auto_approved=() if tool == "read_file" else (declaration,)
            ),
        ),
    )
    payload = {"path": target, **extras[tool]}
    events = []

    async def record(event):
        events.append(event)

    adapter = fake.FakeAdapter(actions=[fake.FakeAction(tool, input=payload)])
    result = await harness.Harness(adapter).run(request, on_event=record)
    assert [type(event) for event in events] == [
        ExecutionStarted, TextProduced, ToolCallObserved,
        ToolResultObserved, ExecutionFinished,
    ]
    _, _, call, observed, finish = events
    assert (call.tool_call_id, call.tool_name, dict(call.input)) == (
        "call-1", tool, payload
    )
    assert observed.tool_call_id == call.tool_call_id
    assert observed.status is expected, (tool, scope, target, observed)
    assert finish.result is result
    if expected is ToolStatus.FAILED:
        assert result.status is ExecutionStatus.FAILED
        assert result.error and observed.output == result.error
    else:
        assert result.status is ExecutionStatus.COMPLETED
        assert result.error is None
    print(f"PASS {tool} scope {scope!r}, target {target!r}: "
          f"{observed.status}, {result.status}, finish/caller identity")


async def main():
    for tool in extras:
        for target in ("docs", "./docs", "/repo/docs"):
            await run_case(tool, "docs/", target, ToolStatus.FAILED)
        await run_case(tool, "docs/", "docs/LICENSE", ToolStatus.SUCCEEDED)
        await run_case(tool, "docs/", "docs/sub/../guide.md", ToolStatus.SUCCEEDED)
        await run_case(tool, "docs/", "docs/../outside.md", ToolStatus.FAILED)
        await run_case(tool, "README", "README", ToolStatus.SUCCEEDED)


asyncio.run(main())
```
