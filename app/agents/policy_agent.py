import logging
import re
from typing import Protocol

from app.models.policy import PolicyAnswer, PolicyGeneration, PolicySource
from app.rag.retriever import PolicyRetriever

logger = logging.getLogger(__name__)

NO_POLICY_ANSWER = "The information is not available in the provided HR policies."
POLICY_ERROR_ANSWER = "I couldn't search the HR policies just now. Please try again in a moment."
POLICY_TOPIC_TERMS = {"annual", "sick", "medical", "certificate", "remote"}
POLICY_TOPIC_SYNONYMS = {
    "doctor": "medical",
    "doctors": "medical",
    "holiday": "annual",
    "holidays": "annual",
    "home": "remote",
    "remotely": "remote",
    "vacation": "annual",
    "wfh": "remote",
}
TOKEN_PATTERN = re.compile(r"[a-z0-9]+")


def policy_topic_terms(text: str) -> set[str]:
    tokens = TOKEN_PATTERN.findall(text.lower())
    normalized = {POLICY_TOPIC_SYNONYMS.get(token, token) for token in tokens}
    return normalized.intersection(POLICY_TOPIC_TERMS)


class AnswerGenerator(Protocol):
    async def generate(self, question: str, contexts: list[str]) -> PolicyGeneration: ...


class LocalGroundedGenerator:
    """Deterministic development generator that only restates retrieved evidence."""

    async def generate(self, question: str, contexts: list[str]) -> PolicyGeneration:
        evidence = " ".join(context.strip() for context in contexts if context.strip())
        question_topics = policy_topic_terms(question)
        evidence_topics = policy_topic_terms(evidence)
        if not evidence or not question_topics or not question_topics.intersection(evidence_topics):
            return PolicyGeneration(message=NO_POLICY_ANSWER, supported=False)
        return PolicyGeneration(
            message=f"According to the supplied HR policy: {evidence}",
            supported=True,
        )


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

        question_topics = policy_topic_terms(question)
        if question_topics:
            matches = [
                match
                for match in matches
                if question_topics.intersection(policy_topic_terms(match.document.page_content))
            ]

        logger.info(
            "Policy retrieval completed",
            extra={"agent": "policy", "outcome": f"matches:{len(matches)}"},
        )
        if not matches:
            return PolicyAnswer(message=NO_POLICY_ANSWER, is_fallback=True)

        try:
            generation = PolicyGeneration.model_validate(
                await self._generator.generate(
                    question, [match.document.page_content for match in matches]
                )
            )
        except Exception:
            logger.exception("Policy answer generation failed", extra={"agent": "policy"})
            return PolicyAnswer(message=POLICY_ERROR_ANSWER, is_fallback=True, error=True)

        if not generation.supported:
            return PolicyAnswer(message=NO_POLICY_ANSWER, is_fallback=True)

        sources = [
            PolicySource(
                section=str(match.document.metadata.get("section", "HR Policy")),
                excerpt=match.document.page_content,
                source=str(match.document.metadata.get("source", "data/hr_policy.md")),
                score=round(match.score, 3),
            )
            for match in matches
        ]
        return PolicyAnswer(message=generation.message, sources=sources)
