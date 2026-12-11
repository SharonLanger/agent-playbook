# Round 04 disposition

Author role — orchestrator, session-fixed GPT-6-based Codex. The exact session model variant and effort are unavailable. The coder and both independent reviewers used GPT-6.2 Sol High. This focused correction needed no new Astra consultation.

Candidate — `27b578cea66e4426882ec400b31891550e821e37`. The same frozen SHA received **PASS** from [design drift](design-drift.md) and **PASS** from [test gaps](test-gap.md). Sharon's explicit [continuation authorization](../status.md#final-design-review-correction-authorization) allowed round 04 and a conditional round 05. Both reviewers passed in round 04. Round 05 was unused.

- DD05 closed. The fake checks the raw terminal component for directory-only spelling before normalization discards it. A directory-only simulated read, edit or write still delivers its unchanged call and matching failed tool result. The harness finishes normally with the failed outcome the caller receives by identity.
- The `docs/` grant remains recursive. The in-scope target `docs/sub/../guide.md` succeeds, and `docs/../outside.md` remains unavailable. The change is lexical and limited to fake action targets. M1, the frozen contract, the original round records and [F01](../../follow-ups.md) were preserved.
- The old-runtime negative control reproduced **nine failures** at `ToolStatus.FAILED` because the old fake reported `ToolStatus.SUCCEEDED`. The three recursive-scope controls passed in the same run. All 12 targeted cases passed on the frozen candidate. The coder ran the tests before runtime edits on the prior application tree, and the independent reviewer separately loaded the previous runtime for the same check. See the [coder report](implementation.md) and [independent mapping](test-gap.md).
- Main was verified at `dec79885519f3e362f309307113fb7b4b91bbc24`. The work continued from draft #76's published head `2e1113b41b9637b3e8fd4b8de05030ca669bfbd2`, whose application tree matched `4dd723159ad5ad84b3a2b7eb89b2b383ba2d3231`. The runtime/test delta consists of the fake adapter and the M2-T04 test module. No guarded amendments or public documentation changes. The originating design session owns guarded registration on #74.

## Local verification

Checks used the frozen candidate, CPython 3.13.5 and the existing locked environment installed with uv 0.13.6.

| Location and command | Observed result |
|---|---|
| `app/` · `.venv/bin/python -m pytest -q tests/execution` | **213 passed** in 1.86s. Independent review confirmed 117 M2 cases and maintained coverage from rounds 01–03. |
| `app/` · `XDG_DATA_HOME=/workspace/scratch/s04-verification/check-share .venv/bin/agent-playbook check` | **4/4 gates passed**. Pyright, Ruff lint and formatting, and **793 tests** in 104.12s. Approved outside-sandbox execution accommodated the existing CrewAI runtime home paths. |
| Repository root · `python3 designs/atlas/build.py --check` | **PASS** on the prior published head, candidate and final report-only descendant. |
| `app/` · `.venv/bin/python tooling/release.py --output /workspace/scratch/s04-verification/round-04.BkkDRIYP/release` | **PASS**. Fresh output, pinned uv on PATH, `UV_CACHE_DIR=/workspace/scratch/s04-uv-cache`, `XDG_DATA_HOME=/workspace/scratch/s04-verification/release-share` and approved outside-sandbox execution. The release repeated the full gate with 793 tests, installed hashed locked dependencies and the wheel into a fresh environment, verified the console and source commit, and observed zero Python socket/DNS attempts. |
| `/workspace/scratch/s04-verification/round-04.BkkDRIYP` · `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-wheel.py 27b578cea66e4426882ec400b31891550e821e37` | **PASS**. Original one-read transcript and finish/caller object identity, outside the checkout. The smoke source is in the [round 03 verification record](../round-03/orchestrator.md#installed-wheel-smoke-source). |
| Same directory · `release/venv/bin/python -I /workspace/scratch/s04-verification/verify-m2-directory-wheel.py 27b578cea66e4426882ec400b31891550e821e37` | **PASS**. All nine directory action targets observed a failed matching tool result and same failed result at finish and caller. Valid normalized read succeeded and the escaping read failed under the recursive scope. No project files were needed. |

Wheel `agent_playbook-0.2.0-py3-none-any.whl` · SHA-256 `bf4cefbeda2ab60783be829ac00e3f449e2de994c35bb47a900e14c3b24de408` · manifest `verified: true`.

Resolved module origins under `/workspace/scratch/s04-verification/round-04.BkkDRIYP/release/venv/lib/python3.13/site-packages/`:

- `agent_playbook/execution/harness.py`
- `agent_playbook/execution/adapters/fake.py`
- `agent_playbook/execution/adapters/fake_mapper.py`

[Draft PR #76](https://github.com/SharonLanger/agent-playbook/pull/76) records the exact published head, comparison to the reviewed code and tests, and hosted PR quality for that head. The report-only delta is the round 04 reports and the status update. The two design PRs remain open and guarded registration stays with the originating design session.

## Installed directory-target smoke source

The installed interpreter ran the following script in isolated mode from outside the checkout, with the tested commit as its argument.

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

assert sys.flags.isolated
assert SOURCE_COMMIT == sys.argv[1]
site_packages = (Path(sys.prefix) / "lib/python3.13/site-packages").resolve()
for module in (harness, fake, fake_mapper):
    origin = Path(module.__file__).resolve()
    assert origin.is_relative_to(site_packages), origin
    print(f"{module.__name__} = {origin}")


async def run_case(tool, path, expected_status):
    declaration = ToolRequest(tool, ("docs/",))
    approvals = () if tool == "read_file" else (declaration,)
    request = ExecutionRequest(
        "Verify an installed fake tool transcript.",
        ExecutionSettings(
            system=SystemSettings(working_directory="/repo"),
            tools=ToolSettings(available=(declaration,)),
            permissions=PermissionSettings(auto_approved=approvals),
        ),
    )
    events = []

    async def record(event):
        events.append(event)

    adapter = fake.FakeAdapter(actions=[fake.FakeAction(tool, input={"path": path})])
    result = await harness.Harness(adapter).run(request, on_event=record)
    assert [type(event) for event in events] == [
        ExecutionStarted,
        TextProduced,
        ToolCallObserved,
        ToolResultObserved,
        ExecutionFinished,
    ]
    _, intro, call, observed, finish = events
    assert (intro.text_id, intro.text) == ("text-1", "Starting the scripted actions.")
    assert (call.tool_call_id, call.tool_name, dict(call.input)) == (
        "call-1", tool, {"path": path}
    )
    assert observed.tool_call_id == call.tool_call_id
    assert observed.status is expected_status, (tool, path, observed)
    assert finish.result is result
    if expected_status is ToolStatus.FAILED:
        assert result.status is ExecutionStatus.FAILED
        assert result.error and observed.output == result.error
    else:
        assert observed.output == "read_file completed"
        assert result.status is ExecutionStatus.COMPLETED
        assert result.final_text is None and result.error is None
    print(f"PASS {tool} {path!r}: {observed.status}, {result.status}, finish/caller identity")


async def main():
    for tool in ("read_file", "edit_file", "write_file"):
        for path in ("docs/", "docs/.", "docs/sub/.."):
            await run_case(tool, path, ToolStatus.FAILED)
    await run_case("read_file", "docs/sub/../guide.md", ToolStatus.SUCCEEDED)
    await run_case("read_file", "docs/../outside.md", ToolStatus.FAILED)


asyncio.run(main())
```
