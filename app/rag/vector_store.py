from dataclasses import dataclass

import numpy as np
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


@dataclass(frozen=True)
class ScoredDocument:
    document: Document
    score: float


class InMemoryVectorStore:
    """A lightweight cosine-similarity index kept in process for this demo."""

    def __init__(self, embeddings: Embeddings) -> None:
        self._embeddings = embeddings
        self._documents: list[Document] = []
        self._vectors = np.empty((0, 0), dtype=np.float64)

    def add_documents(self, documents: list[Document]) -> None:
        if not documents:
            return
        vectors = np.asarray(
            self._embeddings.embed_documents([document.page_content for document in documents]),
            dtype=np.float64,
        )
        self._documents.extend(documents)
        self._vectors = vectors if not self._vectors.size else np.vstack([self._vectors, vectors])

    def similarity_search(self, query: str, limit: int = 3) -> list[ScoredDocument]:
        if not self._documents or not query.strip():
            return []
        query_vector = np.asarray(self._embeddings.embed_query(query), dtype=np.float64)
        if not np.linalg.norm(query_vector):
            return []
        scores = self._vectors @ query_vector
        ranked_indices = np.argsort(scores)[::-1][:limit]
        return [
            ScoredDocument(document=self._documents[index], score=max(0.0, float(scores[index])))
            for index in ranked_indices
            if scores[index] > 0
        ]
