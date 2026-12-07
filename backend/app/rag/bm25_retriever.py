"""Sparse keyword retrieval using BM25Okapi."""

import re
from rank_bm25 import BM25Okapi
from app.utils.logger import get_logger

logger = get_logger(__name__)


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25Retriever:
    """Sparse lexical retriever for exact clause, entity, and number matching."""

    def __init__(self) -> None:
        self.bm25: BM25Okapi | None = None
        self.chunks: list[dict] = []

    def build_index(self, chunks: list[dict]) -> None:
        """Build BM25 index over document chunks."""
        self.chunks = list(chunks)
        if not chunks:
            self.bm25 = None
            return
        tokenized = [_tokenize(c["content"]) for c in chunks]
        self.bm25 = BM25Okapi(tokenized)
        logger.info("Built BM25 index for %d chunks.", len(chunks))

    def search(self, query: str, k: int = 5) -> list[tuple[dict, float]]:
        """Return top-k (chunk, bm25_score) pairs."""
        if self.bm25 is None or not self.chunks:
            return []
        tokens = _tokenize(query)
        scores = self.bm25.get_scores(tokens)
        top_k = min(k, len(self.chunks))
        top_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        return [(self.chunks[i], float(scores[i])) for i in top_idx]
