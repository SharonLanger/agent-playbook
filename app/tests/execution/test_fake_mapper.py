"""Focused tests of evidence in explicit fake-native messages."""

import pytest

from agent_playbook.execution.adapters.fake_mapper import (
    FakeAssistantMessage,
    FakeEventMapper,
    FakeMetadata,
    FakeOutcome,
    FakeTextBlock,
    FakeToolResult,
    FakeToolUseBlock,
)
from agent_playbook.execution.events import (
    TextProduced,
    ToolCallObserved,
    ToolResultObserved,
    ToolStatus,
    to_json_value,
)


def test_t01_ignores_metadata_and_preserves_distinct_completed_text_blocks() -> None:
    mapper = FakeEventMapper()
    assert mapper.map(FakeMetadata("unrecognized_notification")) == []
    assert mapper.map(
        FakeAssistantMessage(
            (
                FakeTextBlock("text-2", "Second section"),
                FakeTextBlock("text-3", "Third section"),
            )
        )
    ) == [
        TextProduced("text-2", "Second section"),
        TextProduced("text-3", "Third section"),
    ]
    with pytest.raises(ValueError, match="TextProduced.text_id.*nonblank"):
        mapper.map(FakeAssistantMessage((FakeTextBlock(" ", "Invalid ID"),)))


@pytest.mark.parametrize(
    ("native_outcome", "expected_status"),
    [
        (FakeOutcome.SUCCESS, ToolStatus.SUCCEEDED),
        (FakeOutcome.UNKNOWN, ToolStatus.UNKNOWN),
    ],
    ids=["known-success", "unknown-outcome"],
)
def test_t08_missing_result_id_stays_absent_after_a_known_call(
    native_outcome: FakeOutcome, expected_status: ToolStatus
) -> None:
    mapper = FakeEventMapper()
    assert mapper.map(
        FakeAssistantMessage(
            (FakeToolUseBlock("007", "read_file", {"path": "docs/example.md"}),)
        )
    ) == [ToolCallObserved("007", "read_file", {"path": "docs/example.md"})]
    (observed,) = mapper.map(
        FakeToolResult({"evidence": ["known payload", None]}, native_outcome)
    )
    assert isinstance(observed, ToolResultObserved)
    assert observed.tool_call_id is None
    assert observed.status is expected_status
    assert to_json_value(observed.output) == {"evidence": ["known payload", None]}


@pytest.mark.parametrize(
    ("native_outcome", "expected_status"),
    [
        (FakeOutcome.SUCCESS, ToolStatus.SUCCEEDED),
        (FakeOutcome.FAILURE, ToolStatus.FAILED),
    ],
    ids=["succeeded", "failed"],
)
def test_t08_known_result_id_preserves_success_and_failure(
    native_outcome: FakeOutcome, expected_status: ToolStatus
) -> None:
    (observed,) = FakeEventMapper().map(
        FakeToolResult("native evidence", native_outcome, " 007 ")
    )
    assert observed == ToolResultObserved(" 007 ", "native evidence", expected_status)
