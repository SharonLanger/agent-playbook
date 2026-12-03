"""Construction-time validation for adapter outcomes."""

from typing import cast

import pytest

from agent_playbook.execution.result import ExecutionResult, ExecutionStatus


def test_t03_t15_exact_execution_status_members() -> None:
    assert {
        name: status.value for name, status in ExecutionStatus.__members__.items()
    } == {
        "COMPLETED": "completed",
        "FAILED": "failed",
        "CANCELLED": "cancelled",
        "INDETERMINATE": "indeterminate",
    }


@pytest.mark.parametrize(
    ("status", "spelling"),
    [
        (ExecutionStatus.COMPLETED, "completed"),
        (ExecutionStatus.FAILED, "failed"),
        (ExecutionStatus.CANCELLED, "cancelled"),
        (ExecutionStatus.INDETERMINATE, "indeterminate"),
    ],
)
def test_t03_t15_result_status_vocabulary_and_optional_evidence(
    status: ExecutionStatus, spelling: str
) -> None:
    assert status.value == spelling

    absent = ExecutionResult(status)
    empty = ExecutionResult(status, final_text="")
    assert absent.status is empty.status is status
    assert absent.final_text is None
    assert empty.final_text == ""
    assert absent.error is empty.error is None


@pytest.mark.parametrize(
    "status",
    [ExecutionStatus.FAILED, ExecutionStatus.CANCELLED, ExecutionStatus.INDETERMINATE],
)
def test_t15_incomplete_outcomes_preserve_partial_text_and_errors(
    status: ExecutionStatus,
) -> None:
    result = ExecutionResult(status, " partial output ", " diagnostic ")
    assert result.status is status
    assert result.final_text == " partial output "
    assert result.error == " diagnostic "


@pytest.mark.parametrize("error", ["could not finish", ""])
def test_t05_t15_completed_result_rejects_a_supplied_error(error: str) -> None:
    with pytest.raises(ValueError) as raised:
        ExecutionResult(ExecutionStatus.COMPLETED, error=error)
    message = str(raised.value)
    assert all(
        part in message for part in ("ExecutionResult", "error", "None", "completed")
    )


def test_t05_result_requires_declared_field_types() -> None:
    with pytest.raises(TypeError, match="ExecutionResult.status.*ExecutionStatus"):
        ExecutionResult(cast(ExecutionStatus, "completed"))
    with pytest.raises(TypeError, match="ExecutionResult.final_text.*string"):
        ExecutionResult(ExecutionStatus.FAILED, final_text=cast(str, 1))
    with pytest.raises(TypeError, match="ExecutionResult.error.*string"):
        ExecutionResult(ExecutionStatus.FAILED, error=cast(str, {"message": "error"}))
