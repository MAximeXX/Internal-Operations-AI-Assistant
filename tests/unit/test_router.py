from app.agents.router import IntentRouter
from app.agents.state import ConversationState
from app.models.chat import Intent
from app.models.leave import LeaveStatus


class FailingClassifier:
    async def classify(self, message: str) -> object:
        raise RuntimeError("model unavailable")


async def test_policy_query_routes_to_rag() -> None:
    decision = await IntentRouter().route(
        "How many annual leave days do employees receive?", ConversationState()
    )

    assert decision.intent == Intent.POLICY


async def test_leave_application_routes_to_leave_workflow() -> None:
    decision = await IntentRouter().route(
        "I want to apply for annual leave next week", ConversationState()
    )

    assert decision.intent == Intent.LEAVE


async def test_ambiguous_message_is_not_forced_to_an_agent() -> None:
    decision = await IntentRouter().route("Hello, can you help me?", ConversationState())

    assert decision.intent == Intent.AMBIGUOUS


async def test_empty_input_is_handled_safely_by_router() -> None:
    decision = await IntentRouter().route("   ", ConversationState())

    assert decision.intent == Intent.AMBIGUOUS


async def test_classifier_failure_uses_deterministic_fallback() -> None:
    decision = await IntentRouter(FailingClassifier()).route(
        "I want to apply for sick leave", ConversationState()
    )

    assert decision.intent == Intent.LEAVE


async def test_punctuated_duplicate_confirmation_returns_to_leave_workflow() -> None:
    state = ConversationState(
        current_intent=Intent.LEAVE,
        submission_status=LeaveStatus.SUBMITTED,
    )

    decision = await IntentRouter().route("Confirm.", state)

    assert decision.intent == Intent.LEAVE
