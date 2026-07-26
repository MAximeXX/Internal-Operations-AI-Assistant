from pathlib import Path

import pytest

from app.agents.policy_agent import (
    NO_POLICY_ANSWER,
    POLICY_ERROR_ANSWER,
    LocalGroundedGenerator,
    PolicyAgent,
)
from app.rag.embeddings import HashingEmbeddings
from app.rag.factory import build_policy_messages
from app.rag.loader import MarkdownPolicyLoader
from app.rag.retriever import SimilarityPolicyRetriever
from app.rag.splitter import split_policy_documents
from app.rag.vector_store import InMemoryVectorStore, ScoredDocument

POLICY_PATH = Path("data/hr_policy.md")


def build_agent() -> PolicyAgent:
    documents = split_policy_documents(MarkdownPolicyLoader(POLICY_PATH).load())
    store = InMemoryVectorStore(HashingEmbeddings())
    store.add_documents(documents)
    return PolicyAgent(SimilarityPolicyRetriever(store), LocalGroundedGenerator())


@pytest.mark.parametrize(
    ("question", "expected", "section"),
    [
        ("How many days of annual leave do employees get?", "15 days", "Annual Leave"),
        ("What is the paid sick leave entitlement?", "12 days", "Sick Leave"),
        (
            "When is a medical certificate required for sick leave?",
            "exceeds 2 consecutive days",
            "Sick Leave",
        ),
        ("How often can I work remotely?", "2 days per week", "Remote Work"),
    ],
)
async def test_policy_answers_are_grounded(question: str, expected: str, section: str) -> None:
    answer = await build_agent().answer(question)

    assert expected in answer.message
    assert [source.section for source in answer.sources] == [section]
    assert answer.is_fallback is False


async def test_unsupported_question_uses_policy_fallback() -> None:
    answer = await build_agent().answer("Does the company reimburse gym memberships?")

    assert answer.message == NO_POLICY_ANSWER
    assert answer.sources == []
    assert answer.is_fallback is True


async def test_empty_question_uses_policy_fallback() -> None:
    answer = await build_agent().answer("  ")

    assert answer.message == NO_POLICY_ANSWER
    assert answer.is_fallback is True


class FailingRetriever:
    def retrieve(self, query: str) -> list[ScoredDocument]:
        raise RuntimeError("index unavailable")


class EmptyRetriever:
    def retrieve(self, query: str) -> list[ScoredDocument]:
        return []


class FailingGenerator:
    async def generate(self, question: str, contexts: list[str]) -> object:
        raise RuntimeError("model unavailable")


class MalformedGenerator:
    async def generate(self, question: str, contexts: list[str]) -> object:
        return {"supported": True, "message": ""}


async def test_retriever_failure_returns_safe_error() -> None:
    answer = await PolicyAgent(FailingRetriever(), LocalGroundedGenerator()).answer("annual leave")

    assert answer.message == POLICY_ERROR_ANSWER
    assert answer.error is True


async def test_empty_retrieval_returns_policy_fallback() -> None:
    answer = await PolicyAgent(EmptyRetriever(), LocalGroundedGenerator()).answer("annual leave")

    assert answer.message == NO_POLICY_ANSWER
    assert answer.is_fallback is True


async def test_generator_failure_returns_safe_error() -> None:
    source_agent = build_agent()
    answer = await PolicyAgent(source_agent._retriever, FailingGenerator()).answer("annual leave")

    assert answer.message == POLICY_ERROR_ANSWER
    assert answer.error is True


async def test_unsupported_maternity_leave_uses_policy_fallback() -> None:
    answer = await build_agent().answer("What is the maternity leave policy?")

    assert answer.message == NO_POLICY_ANSWER
    assert answer.sources == []
    assert answer.is_fallback is True


async def test_malformed_generator_output_returns_safe_error() -> None:
    source_agent = build_agent()
    answer = await PolicyAgent(source_agent._retriever, MalformedGenerator()).answer("annual leave")

    assert answer.message == POLICY_ERROR_ANSWER
    assert answer.sources == []
    assert answer.error is True


def test_policy_prompt_contains_retrieved_context_and_question() -> None:
    evidence = "Unique retrieved evidence: employees receive 15 days."
    question = "What is the annual leave entitlement?"

    messages = build_policy_messages(question, [evidence])

    assert evidence in messages[0].content
    assert question == messages[1].content
