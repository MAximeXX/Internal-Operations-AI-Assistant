from datetime import datetime
from pathlib import Path

from app.agents.leave_agent import LeaveAgent
from app.agents.leave_extractor import LocalLeaveExtractor
from app.agents.router import IntentRouter
from app.agents.state import InMemorySessionStore
from app.core.config import Settings
from app.models.chat import Intent
from app.models.leave import LeaveApiResult, LeaveRequest, LeaveStatus
from app.rag.factory import build_policy_agent
from app.services.conversation_service import ConversationService


class FixedClock:
    def now(self, timezone: str) -> datetime:
        return datetime(2026, 7, 21, 12)


class FakeLeaveApi:
    def __init__(self) -> None:
        self.calls: list[LeaveRequest] = []

    async def submit(self, request: LeaveRequest) -> LeaveApiResult:
        self.calls.append(request)
        return LeaveApiResult(
            success=True,
            status_code=201,
            reference_id="123",
            created_at="2026-07-21T13:42:12Z",
        )


def build_service(api: FakeLeaveApi | None = None) -> tuple[ConversationService, FakeLeaveApi]:
    settings = Settings(app_env="test", policy_path=Path("data/hr_policy.md"))
    resolved_api = api or FakeLeaveApi()
    service = ConversationService(
        IntentRouter(),
        build_policy_agent(settings),
        LeaveAgent(LocalLeaveExtractor(), resolved_api, FixedClock(), settings.timezone),
        InMemorySessionStore(),
    )
    return service, resolved_api


async def test_policy_workflow_returns_source_evidence() -> None:
    service, _ = build_service()

    response = await service.handle("policy-session", "How much annual leave do I get?")

    assert response.intent == Intent.POLICY
    assert "15 days" in response.message
    assert response.sources[0].section == "Annual Leave"


async def test_ambiguous_workflow_returns_useful_guidance() -> None:
    service, _ = build_service()

    response = await service.handle("ambiguous-session", "Hello")

    assert response.intent == Intent.AMBIGUOUS
    assert "HR policy" in response.message
    assert "leave request" in response.message


async def test_unsupported_policy_question_returns_grounded_fallback() -> None:
    service, _ = build_service()

    response = await service.handle("unsupported-session", "What is the dress code policy?")

    assert response.intent == Intent.POLICY
    assert response.sources == []
    assert "not available in the provided HR policies" in response.message


async def test_multiturn_leave_workflow_persists_and_submits_after_confirmation() -> None:
    service, api = build_service()

    first = await service.handle("leave-session", "I want to apply for annual leave")
    second = await service.handle("leave-session", "user@example.com")
    third = await service.handle("leave-session", "from 2026-08-01 to 2026-08-05")

    assert first.leave_status == LeaveStatus.COLLECTING
    assert second.leave_status == LeaveStatus.COLLECTING
    assert third.confirmation_required is True
    assert api.calls == []

    submitted = await service.handle("leave-session", "confirm")
    duplicate = await service.handle("leave-session", "confirm")

    assert submitted.success is True
    assert submitted.leave_status == LeaveStatus.SUBMITTED
    assert duplicate.success is True
    assert len(api.calls) == 1


async def test_new_leave_request_starts_with_fresh_state_after_submission() -> None:
    service, api = build_service()
    await service.handle(
        "restart-submitted",
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
    )
    await service.handle("restart-submitted", "confirm")

    response = await service.handle(
        "restart-submitted",
        "Sick leave from 2026-09-01 to 2026-09-02 for other@example.com",
    )

    assert response.confirmation_required is True
    assert "Employee email: other@example.com" in response.message
    assert "Leave type: Sick" in response.message
    assert len(api.calls) == 1


async def test_new_leave_request_starts_with_fresh_state_after_cancellation() -> None:
    service, api = build_service()
    await service.handle(
        "restart-cancelled",
        "Annual leave from 2026-08-01 to 2026-08-05 for user@example.com",
    )
    cancelled = await service.handle("restart-cancelled", "cancel")

    response = await service.handle(
        "restart-cancelled",
        "Sick leave from 2026-09-01 to 2026-09-02 for other@example.com",
    )

    assert cancelled.leave_status == LeaveStatus.CANCELLED
    assert response.confirmation_required is True
    assert "Employee email: other@example.com" in response.message
    assert "Leave type: Sick" in response.message
    assert api.calls == []
