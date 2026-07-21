import hashlib
import re

import numpy as np
from langchain_core.embeddings import Embeddings

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
STOP_WORDS = {
    "a",
    "about",
    "are",
    "can",
    "company",
    "do",
    "does",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "me",
    "my",
    "of",
    "on",
    "policy",
    "tell",
    "the",
    "to",
    "what",
    "when",
    "with",
}
SYNONYMS = {
    "doctor": "medical",
    "doctors": "medical",
    "home": "remote",
    "holiday": "annual leave",
    "holidays": "annual leave",
    "remote": "remote work",
    "remotely": "remote work",
    "vacation": "annual leave",
    "wfh": "remote work",
}


class HashingEmbeddings(Embeddings):
    """Small deterministic embedding provider for offline development and tests."""

    def __init__(self, dimensions: int = 384) -> None:
        self.dimensions = dimensions

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)

    def _embed(self, text: str) -> list[float]:
        expanded = text.lower()
        for source, target in SYNONYMS.items():
            expanded = re.sub(rf"\b{re.escape(source)}\b", f" {target} ", expanded)
        tokens = [
            token
            for token in TOKEN_PATTERN.findall(expanded)
            if token not in STOP_WORDS and len(token) > 1
        ]
        vector = np.zeros(self.dimensions, dtype=np.float64)
        for token in tokens:
            digest = hashlib.blake2b(token.encode(), digest_size=8).digest()
            index = int.from_bytes(digest, "little") % self.dimensions
            vector[index] += 1.0
        norm = np.linalg.norm(vector)
        if norm:
            vector /= norm
        return vector.tolist()
