from typing import Protocol

from app.rag.vector_store import InMemoryVectorStore, ScoredDocument


class PolicyRetriever(Protocol):
    def retrieve(self, query: str) -> list[ScoredDocument]: ...


class SimilarityPolicyRetriever:
    def __init__(
        self,
        vector_store: InMemoryVectorStore,
        limit: int = 3,
        minimum_score: float = 0.15,
        relative_threshold: float = 0.75,
    ) -> None:
        self._vector_store = vector_store
        self._limit = limit
        self._minimum_score = minimum_score
        self._relative_threshold = relative_threshold

    def retrieve(self, query: str) -> list[ScoredDocument]:
        matches = self._vector_store.similarity_search(query, self._limit)
        if not matches or matches[0].score < self._minimum_score:
            return []
        threshold = max(self._minimum_score, matches[0].score * self._relative_threshold)
        return [match for match in matches if match.score >= threshold]
