import logging
import re
from typing import Protocol

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.agents.state import ConversationState
from app.core.config import Settings
from app.models.chat import Intent, IntentDecision
from app.models.leave import LeaveStatus
from app.prompts.router_prompt import ROUTER_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class IntentClassifier(Protocol):
    async def classify(self, message: str) -> IntentDecision: ...


class OpenAIIntentClassifier:
    def __init__(self, settings: Settings) -> None:
        model = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
            temperature=0,
        )
        self._model = model.with_structured_output(IntentDecision)
        self._prompt = ChatPromptTemplate.from_messages(
            [("system", ROUTER_SYSTEM_PROMPT), ("human", "{message}")]
        )

    async def classify(self, message: str) -> IntentDecision:
        response = await self._model.ainvoke(self._prompt.format_messages(message=message))
        return IntentDecision.model_validate(response)


class IntentRouter:
    def __init__(self, classifier: IntentClassifier | None = None) -> None:
        self._classifier = classifier

    async def route(self, message: str, state: ConversationState) -> IntentDecision:
        normalized = " ".join(message.lower().strip().split())
        if state.current_intent == Intent.LEAVE and state.submission_status in {
            LeaveStatus.COLLECTING,
            LeaveStatus.AWAITING_CONFIRMATION,
            LeaveStatus.FAILED,
        }:
            return IntentDecision(intent=Intent.LEAVE, reason="Active leave workflow")
        if (
            state.current_intent == Intent.LEAVE
            and state.submission_status == LeaveStatus.SUBMITTED
            and normalized in {"confirm", "confirm request", "submit", "submit request"}
        ):
            return IntentDecision(intent=Intent.LEAVE, reason="Duplicate confirmation check")

        if self._classifier is not None:
            try:
                return await self._classifier.classify(message)
            except Exception:
                logger.exception("Structured intent classification failed; using fallback")

        return self._fallback(message)

    @staticmethod
    def _fallback(message: str) -> IntentDecision:
        normalized = " ".join(re.sub(r"[-_]+", " ", message.lower()).split())
        leave_action_patterns = (
            r"\b(apply|applying|book|request|submit)\b.*\bleave\b",
            r"\b(i need|i want|i would like)\b.*\b(leave|time off)\b",
            r"\btake\b.*\b(days? off|leave|time off)\b",
            r"\bleave\b.*\bfrom\b.*\bto\b",
        )
        if any(re.search(pattern, normalized) for pattern in leave_action_patterns):
            return IntentDecision(intent=Intent.LEAVE, reason="Leave application language")

        policy_terms = (
            "annual leave",
            "sick leave",
            "maternity leave",
            "parental leave",
            "vacation",
            "medical certificate",
            "remote work",
            "work remotely",
            "work from home",
            "hr policy",
            "policy",
            "entitlement",
            "dress code",
            "benefit",
            "expense",
            "overtime",
        )
        if any(term in normalized for term in policy_terms):
            return IntentDecision(intent=Intent.POLICY, reason="HR policy language")

        return IntentDecision(
            intent=Intent.AMBIGUOUS,
            reason="No reliable policy or leave-application signal",
        )


def build_intent_router(settings: Settings) -> IntentRouter:
    classifier = OpenAIIntentClassifier(settings) if settings.llm_provider == "openai" else None
    return IntentRouter(classifier)
