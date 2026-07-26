from datetime import datetime

import pytest

from app.agents.leave_agent import LeaveAgent
from app.agents.leave_extractor import LocalLeaveExtractor
from app.agents.state import ConversationState
from app.models.leave import LeaveApiResult, LeaveRequest, LeaveStatus


class FixedClock:
    def now(self, timezone: str) -> datetime:
        assert timezone == "Australia/Sydney"
        return datetime(2026, 7, 21, 12, 0, 0)


class FakeLeaveApi:
    def __init__(self, result: LeaveApiResult | None = None) -> None:
        self.calls: list[LeaveRequest] = []
        self.result = result or LeaveApiResult(
            success=True,
            status_code=201,
            reference_id="123",
            created_at="2026-07-21T13:42:12Z",
        )

    async def submit(self, request: LeaveRequest) -> LeaveApiResult:
        self.calls.append(request)
        return self.result


class RelativeDateExtractor:
    async def extract(self, message: str, existing: object, relative_base: datetime) -> object:
        from app.models.leave import LeaveExtraction

        return LeaveExtraction(start_date="next Monday")


def build_agent(api: FakeLeaveApi | None = None) -> tuple[LeaveAgent, FakeLeaveApi]:
    resolved_api = api or FakeLeaveApi()
    return (
        LeaveAgent(
            LocalLeaveExtractor(),
            resolved_api,
            FixedClock(),
            "Australia/Sydney",
        ),
        resolved_api,
    )


async def test_all_fields_produce_confirmation_without_api_call() -> None:
    agent, api = build_agent()
    state = ConversationState()

    turn = await agent.handle(
        "Apply for Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )

    assert turn.confirmation_required is True
    assert "Employee email: user@example.com" in turn.message
    assert "Start date: 2026-08-01" in turn.message
    assert state.submission_status == LeaveStatus.AWAITING_CONFIRMATION
    assert api.calls == []


@pytest.mark.parametrize(
    ("message", "missing"),
    [
        ("Annual leave from 2026-08-01 to 2026-08-05", "employee email"),
        ("Leave from 2026-08-01 to 2026-08-05 for user@example.com", "leave type"),
        ("Annual leave ending 2026-08-05 for user@example.com", "start date"),
        ("Annual leave starting 2026-08-01 for user@example.com", "end date"),
    ],
)
async def test_missing_fields_trigger_targeted_follow_up(message: str, missing: str) -> None:
    agent, _ = build_agent()

    turn = await agent.handle(message, ConversationState())

    assert missing in turn.message
    assert turn.confirmation_required is False


async def test_multi_turn_completion_preserves_existing_fields() -> None:
    agent, _ = build_agent()
    state = ConversationState()

    await agent.handle("I want annual leave", state)
    await agent.handle("My email is user@example.com", state)
    await agent.handle("2026-08-01", state)
    turn = await agent.handle("2026-08-05", state)

    assert turn.confirmation_required is True
    assert state.leave_fields.employee_email == "user@example.com"
    assert state.leave_fields.leave_type == "Annual"
    assert state.leave_fields.start_date.isoformat() == "2026-08-01"
    assert state.leave_fields.end_date.isoformat() == "2026-08-05"


async def test_invalid_email_is_reported() -> None:
    agent, _ = build_agent()

    turn = await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05, email not-an-email",
        ConversationState(),
    )

    assert "valid employee email" in turn.message


async def test_invalid_date_is_reported() -> None:
    agent, _ = build_agent()

    turn = await agent.handle(
        "Annual leave from 2026-02-30 to 2026-03-02 for user@example.com",
        ConversationState(),
    )

    assert "valid start date" in turn.message


async def test_end_date_before_start_date_is_reported() -> None:
    agent, _ = build_agent()

    turn = await agent.handle(
        "Annual leave from 2026-08-05 to 2026-08-01 for user@example.com",
        ConversationState(),
    )

    assert "End date cannot be earlier" in turn.message


async def test_relative_date_uses_injected_clock() -> None:
    agent, _ = build_agent()
    state = ConversationState()

    await agent.handle("Annual leave for user@example.com starting next Monday", state)

    assert state.leave_fields.start_date.isoformat() == "2026-07-27"


async def test_model_relative_date_is_normalized_with_injected_clock() -> None:
    api = FakeLeaveApi()
    agent = LeaveAgent(RelativeDateExtractor(), api, FixedClock(), "Australia/Sydney")
    state = ConversationState()

    await agent.handle("next Monday", state)

    assert state.leave_fields.start_date.isoformat() == "2026-07-27"


async def test_confirmation_submits_once() -> None:
    agent, api = build_agent()
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )

    first = await agent.handle("Confirm.", state)
    second = await agent.handle("Confirm.", state)

    assert first.submitted is True
    assert second.submitted is True
    assert "no duplicate" in second.message
    assert len(api.calls) == 1


async def test_cancellation_does_not_submit() -> None:
    agent, api = build_agent()
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )

    turn = await agent.handle("Cancel this request.", state)

    assert turn.cancelled is True
    assert state.submission_status == LeaveStatus.CANCELLED
    assert api.calls == []


async def test_field_correction_before_confirmation() -> None:
    agent, api = build_agent()
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )

    turn = await agent.handle("Change the end date to 2026-08-07", state)

    assert turn.confirmation_required is True
    assert "End date: 2026-08-07" in turn.message
    assert api.calls == []


async def test_start_date_correction_updates_start_not_end() -> None:
    agent, api = build_agent()
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )

    turn = await agent.handle("Change the start date to 2026-08-02", state)

    assert turn.confirmation_required is True
    assert "Start date: 2026-08-02" in turn.message
    assert "End date: 2026-08-05" in turn.message
    assert api.calls == []


async def test_invalid_date_correction_is_reported_instead_of_ignored() -> None:
    agent, api = build_agent()
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )

    turn = await agent.handle("Change the end date to 2026-02-30", state)

    assert turn.confirmation_required is False
    assert "valid end date" in turn.message
    assert state.leave_fields.end_date is None
    assert state.submission_status == LeaveStatus.COLLECTING
    assert api.calls == []


async def test_api_failure_is_exposed_and_retryable() -> None:
    failed_api = FakeLeaveApi(
        LeaveApiResult(
            success=False, error_message="The leave service timed out. Please try again."
        )
    )
    agent, _ = build_agent(failed_api)
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )

    turn = await agent.handle("confirm", state)

    assert turn.error is True
    assert "timed out" in turn.message
    assert state.submission_status == LeaveStatus.FAILED


async def test_new_request_can_begin_after_successful_submission() -> None:
    agent, api = build_agent()
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )
    await agent.handle("confirm", state)

    turn = await agent.handle(
        "Sick leave from 2026-09-01 to 2026-09-02 for other@example.com",
        state,
    )

    assert turn.confirmation_required is True
    assert "Employee email: other@example.com" in turn.message
    assert "Leave type: Sick" in turn.message
    assert state.submission_status == LeaveStatus.AWAITING_CONFIRMATION
    assert len(api.calls) == 1


async def test_new_request_can_begin_after_cancellation_without_stale_fields() -> None:
    agent, api = build_agent()
    state = ConversationState()
    await agent.handle(
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
        state,
    )
    await agent.handle("cancel", state)

    turn = await agent.handle(
        "Sick leave from 2026-09-01 to 2026-09-02 for other@example.com",
        state,
    )

    assert turn.confirmation_required is True
    assert "Employee email: other@example.com" in turn.message
    assert "Leave type: Sick" in turn.message
    assert state.submission_status == LeaveStatus.AWAITING_CONFIRMATION
    assert api.calls == []
