"""Exercise the demo's real -m entry point without real waits (M3-T02/T05/T06)."""

import runpy
import sys
from io import StringIO
from pathlib import Path

import pytest

from agent_playbook.execution.adapters import fake

_MODULE = "agent_playbook.agents.demo"
_FIRST_CALL = [
    "DemoAgent started",
    "Starting the scripted actions.",
    "call-1  read_file docs/intro.md",
]
_FIRST_RESULT = "call-1  succeeded"
_SECOND_CALL = "call-2  read_file docs/setup.md"
_FINISH = ["call-2  succeeded", "Finished  completed"]
_COMPLETED = [*_FIRST_CALL, _FIRST_RESULT, _SECOND_CALL, *_FINISH]
_ERROR = "DemoAgent failed: Fake session disconnected after 1 actions\n"


@pytest.mark.parametrize(
    ("args", "expected_waits", "expected_output", "expected_timeline", "exit_code"),
    [
        pytest.param([], [], _COMPLETED, _COMPLETED, 0, id="omitted"),
        pytest.param(["--delay", "0"], [], _COMPLETED, _COMPLETED, 0, id="zero"),
        pytest.param(
            ["--delay", "15"],
            [15, 15],
            _COMPLETED,
            [*_FIRST_CALL, 15, _FIRST_RESULT, _SECOND_CALL, 15, *_FINISH],
            0,
            id="paced-success",
        ),
        pytest.param(
            ["--disconnect"],
            [],
            [*_FIRST_CALL, _FIRST_RESULT],
            [*_FIRST_CALL, _FIRST_RESULT, _ERROR.rstrip()],
            1,
            id="disconnect",
        ),
        pytest.param(
            ["--disconnect", "--delay", "15"],
            [15],
            [*_FIRST_CALL, _FIRST_RESULT],
            [*_FIRST_CALL, 15, _FIRST_RESULT, _ERROR.rstrip()],
            1,
            id="paced-disconnect",
        ),
    ],
)
def test_m3_t02_t05_module_output_and_waits(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    args: list[str],
    expected_waits: list[float],
    expected_output: list[str],
    expected_timeline: list[str | float],
    exit_code: int,
) -> None:
    waits: list[float] = []
    timeline: list[str | float] = []

    class LiveOutput(StringIO):
        def flush(self) -> None:
            super().flush()
            timeline.append(self.getvalue().splitlines()[-1])

    async def record_sleep(seconds: float) -> None:
        waits.append(seconds)
        timeline.append(seconds)

    output, errors = LiveOutput(), LiveOutput()
    monkeypatch.setattr(fake, "sleep", record_sleep)
    monkeypatch.setattr(sys, "argv", [_MODULE, *args])
    monkeypatch.setattr(sys, "stdout", output)
    monkeypatch.setattr(sys, "stderr", errors)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as caught:
        runpy.run_module(_MODULE, run_name="__main__", alter_sys=True)

    assert caught.value.code == exit_code
    assert output.getvalue().splitlines() == expected_output
    assert errors.getvalue() == (_ERROR if exit_code else "")
    assert waits == expected_waits
    assert timeline == expected_timeline


@pytest.mark.parametrize(
    "args",
    [
        pytest.param(["--delay", "-1"], id="negative"),
        pytest.param(["--delay", "nan"], id="nan"),
        pytest.param(["--delay", "inf"], id="positive-infinity"),
        pytest.param(["--delay=-inf"], id="negative-infinity"),
        pytest.param(["--delay", "soon"], id="nonnumeric"),
        pytest.param(["--delay"], id="missing-value"),
    ],
)
def test_m3_t06_invalid_cli_delay_exits_before_execution(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], args: list[str]
) -> None:
    monkeypatch.setattr(sys, "argv", [_MODULE, *args])

    with pytest.raises(SystemExit) as caught:
        runpy.run_module(_MODULE, run_name="__main__", alter_sys=True)

    stdout, stderr = capsys.readouterr()
    assert caught.value.code == 2
    assert stdout == ""
    assert "usage:" in stderr and "error:" in stderr and "--delay" in stderr
