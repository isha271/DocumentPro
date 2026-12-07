"""Hybrid retriever combining Dense Vector Search, BM25, and Maximal Marginal Relevance (MMR)."""

import re
import numpy as np
from app.utils.logger import get_logger

logger = get_logger(__name__)


def _jaccard(a: str, b: str) -> float:
    tokens_a = set(re.findall(r"[a-z0-9]+", a.lower()))
    tokens_b = set(re.findall(r"[a-z0-9]+", b.lower()))
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


class HybridRetriever:
    """Combines Dense semantic retrieval, BM25 lexical retrieval, and MMR diversity reranking."""

    def __init__(
        self,
        dense_store,
        bm25_retriever,
        dense_weight: float = 0.55,
        mmr_lambda: float = 0.75,
    ) -> None:
        self.dense_store = dense_store
        self.bm25 = bm25_retriever
        self.dense_weight = dense_weight
        self.mmr_lambda = mmr_lambda

    def retrieve(
        self, query: str, query_embedding: np.ndarray, k: int = 5
    ) -> list[dict]:
        """Retrieve top-k diverse, high-relevance chunks using Dense + BM25 + MMR."""
        candidate_k = max(k * 3, 10)
        dense_results = self.dense_store.search(query_embedding, k=candidate_k)
        bm25_results = self.bm25.search(query, k=candidate_k)

        dense_raw = {c["chunk_id"]: score for c, score in dense_results}
        bm25_raw = {c["chunk_id"]: score for c, score in bm25_results}

        dense_norm = self._normalize_scores(dense_raw)
        bm25_norm = self._normalize_scores(bm25_raw)

        chunk_map: dict[int, dict] = {}
        for chunk, _ in dense_results + bm25_results:
            chunk_map[chunk["chunk_id"]] = chunk

        if not chunk_map:
            return []

        candidates: list[dict] = []
        for cid, chunk in chunk_map.items():
            d_score = dense_norm.get(cid, 0.0)
            b_score = bm25_norm.get(cid, 0.0)
            hybrid_score = self.dense_weight * d_score + (1.0 - self.dense_weight) * b_score
            candidates.append(
                {
                    **chunk,
                    "retrieval_score": round(float(hybrid_score), 4),
                    "dense_score": round(float(d_score), 4),
                    "bm25_score": round(float(b_score), 4),
                    "source": "hybrid_mmr",
                }
            )

        # Maximal Marginal Relevance (MMR) selection for diversity
        selected: list[dict] = []
        remaining = sorted(candidates, key=lambda x: x["retrieval_score"], reverse=True)

        while remaining and len(selected) < k:
            if not selected:
                selected.append(remaining.pop(0))
                continue

            best_idx = 0
            best_mmr = -1e9
            for idx, cand in enumerate(remaining):
                redundancy = max(
                    _jaccard(cand["content"], sel["content"]) for sel in selected
                )
                mmr_score = (
                    self.mmr_lambda * cand["retrieval_score"]
                    - (1.0 - self.mmr_lambda) * redundancy
                )
                if mmr_score > best_mmr:
                    best_mmr = mmr_score
                    best_idx = idx
            selected.append(remaining.pop(best_idx))

        return selected

    @staticmethod
    def _normalize_scores(scores: dict[int, float]) -> dict[int, float]:
        if not scores:
            return {}
        vals = list(scores.values())
        min_v, max_v = min(vals), max(vals)
        if max_v - min_v < 1e-9:
            return {k: (1.0 if max_v > 0 else 0.0) for k in scores}
        return {k: (v - min_v) / (max_v - min_v) for k, v in scores.items()}
