"""Multi-factor confidence scoring for RAG retrieval and generated answers."""

import re

_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "in", "on", "at", "to", "for",
    "of", "and", "or", "by", "with", "that", "this", "it", "be", "as", "from",
    "what", "which", "who", "when", "where", "how", "does", "do", "can", "will",
}


def _content_terms(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in _STOPWORDS}


class ConfidenceScorer:
    """Calculates retrieval confidence, grounding overlap, and hallucination risk."""

    def __init__(self, confidence_threshold: float = 0.65) -> None:
        self.confidence_threshold = confidence_threshold

    def score_retrieval(self, retrieved_chunks: list[dict]) -> float:
        """Score retrieval quality from average relevance, coverage, and top-1/top-2 gap."""
        if not retrieved_chunks:
            return 0.0

        scores = [float(c.get("retrieval_score", 0.0)) for c in retrieved_chunks]
        avg_score = sum(scores) / len(scores)
        top_score = scores[0]
        coverage_score = min(len(retrieved_chunks) / 4.0, 1.0)
        gap_score = (
            min((scores[0] - scores[1]) * 3.0, 1.0) if len(scores) > 1 else 0.5
        )

        combined = (
            0.40 * top_score
            + 0.30 * avg_score
            + 0.15 * coverage_score
            + 0.15 * gap_score
        )
        return round(float(min(max(combined, 0.0), 1.0)), 4)

    def score_answer(
        self, answer: str, retrieved_chunks: list[dict], query: str
    ) -> dict:
        """Compute composite confidence score and grounding metrics for an answer."""
        retrieval_conf = self.score_retrieval(retrieved_chunks)
        context_text = " ".join(c.get("content", "") for c in retrieved_chunks)
        grounding_score = self._calculate_grounding(answer, context_text, query)

        final_confidence = round(0.55 * retrieval_conf + 0.45 * grounding_score, 4)
        risk = self._classify_risk(final_confidence)

        return {
            "confidence": final_confidence,
            "is_grounded": grounding_score >= 0.45,
            "hallucination_risk": risk,
            "requires_review": final_confidence < self.confidence_threshold,
            "retrieval_confidence": retrieval_conf,
            "grounding_confidence": round(grounding_score, 4),
        }

    def _calculate_grounding(self, answer: str, context: str, query: str) -> float:
        query_terms = _content_terms(query)
        context_terms = _content_terms(context)
        answer_terms = _content_terms(answer)

        if not context_terms:
            return 0.0

        query_cov = (
            len(query_terms & context_terms) / len(query_terms) if query_terms else 0.5
        )
        answer_cov = (
            len(answer_terms & context_terms) / len(answer_terms) if answer_terms else 0.0
        )
        return float(0.4 * query_cov + 0.6 * answer_cov)

    @staticmethod
    def _classify_risk(confidence: float) -> str:
        if confidence >= 0.75:
            return "low"
        if confidence >= 0.50:
            return "medium"
        return "high"
