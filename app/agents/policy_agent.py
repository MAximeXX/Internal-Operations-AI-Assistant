import logging
from typing import Protocol

from app.models.policy import PolicyAnswer, PolicySource
from app.rag.retriever import PolicyRetriever

logger = logging.getLogger(__name__)

NO_POLICY_ANSWER = "The information is not available in the provided HR policies."
POLICY_ERROR_ANSWER = "I couldn't search the HR policies just now. Please try again in a moment."


class AnswerGenerator(Protocol):
    async def generate(self, question: str, contexts: list[str]) -> str: ...


class LocalGroundedGenerator:
    """Deterministic development generator that only restates retrieved evidence."""

    async def generate(self, question: str, contexts: list[str]) -> str:
        del question
        evidence = " ".join(context.strip() for context in contexts if context.strip())
        if not evidence:
            return NO_POLICY_ANSWER
        return f"According to the supplied HR policy: {evidence}"


class PolicyAgent:
    def __init__(self, retriever: PolicyRetriever, generator: AnswerGenerator) -> None:
        self._retriever = retriever
        self._generator = generator

    async def answer(self, question: str) -> PolicyAnswer:
        if not question.strip():
            return PolicyAnswer(message=NO_POLICY_ANSWER, is_fallback=True)

        try:
            matches = self._retriever.retrieve(question)
        except Exception:
            logger.exception("Policy retrieval failed", extra={"agent": "policy"})
            return PolicyAnswer(message=POLICY_ERROR_ANSWER, is_fallback=True, error=True)

        logger.info(
            "Policy retrieval completed",
            extra={"agent": "policy", "outcome": f"matches:{len(matches)}"},
        )
        if not matches:
            return PolicyAnswer(message=NO_POLICY_ANSWER, is_fallback=True)

        try:
            message = await self._generator.generate(
                question, [match.document.page_content for match in matches]
            )
        except Exception:
            logger.exception("Policy answer generation failed", extra={"agent": "policy"})
            return PolicyAnswer(message=POLICY_ERROR_ANSWER, is_fallback=True, error=True)

        sources = [
            PolicySource(
                section=str(match.document.metadata.get("section", "HR Policy")),
                excerpt=match.document.page_content,
                source=str(match.document.metadata.get("source", "data/hr_policy.md")),
                score=round(match.score, 3),
            )
            for match in matches
        ]
        return PolicyAnswer(message=message, sources=sources)
