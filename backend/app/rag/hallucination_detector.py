"""5-layer hallucination detection engine for enterprise RAG outputs."""

import re
from app.utils.logger import get_logger

logger = get_logger(__name__)

_COMMON_CAPITALIZED = {
    "The", "This", "That", "These", "Those", "Based", "According", "Section",
    "Article", "Clause", "However", "Additionally", "Furthermore", "Therefore",
    "Note", "Summary", "Yes", "No", "Payment", "Liability", "Termination",
    "Confidentiality", "Agreement", "Contract", "Document", "Under", "Per",
    "In", "On", "At", "For", "By", "With", "From", "All", "Any", "Each",
}

_CONTRADICTION_PAIRS = [
    ("unlimited liability", "capped at"),
    ("no termination", "may terminate"),
    ("waived", "subject to"),
    ("never", "shall"),
    ("prohibited", "permitted"),
]


class HallucinationDetector:
    """Multi-layer hallucination detector (contradiction, evidence, temporal, numerical, entity)."""

    def __init__(self) -> None:
        self.detection_layers = [
            self.detect_contradiction,
            self.detect_missing_evidence,
            self.detect_temporal_inconsistency,
            self.detect_numerical_hallucinations,
            self.detect_entity_hallucinations,
        ]

    def detect_hallucinations(
        self, answer: str, context: list[dict], query: str
    ) -> dict:
        """Run all 5 detection layers and aggregate severity."""
        detected_issues: list[dict] = []
        for layer in self.detection_layers:
            issue = layer(answer, context, query)
            if issue:
                detected_issues.append(issue)

        is_hallucination = len(detected_issues) > 0
        severity_scores = [i.get("severity_score", 0.5) for i in detected_issues]
        avg_severity = (
            round(sum(severity_scores) / len(severity_scores), 4)
            if severity_scores
            else 0.0
        )

        return {
            "is_hallucination": is_hallucination,
            "confidence": avg_severity,
            "detected_issues": detected_issues,
            "flagged_for_review": is_hallucination and avg_severity >= 0.6,
            "num_issues": len(detected_issues),
        }

    def detect_contradiction(
        self, answer: str, context: list[dict], query: str
    ) -> dict | None:
        """Layer 1: Detect explicit semantic contradictions against retrieved context."""
        ctx_text = " ".join(c.get("content", "") for c in context).lower()
        ans_lower = answer.lower()

        for ans_phrase, ctx_phrase in _CONTRADICTION_PAIRS:
            if ans_phrase in ans_lower and ctx_phrase in ctx_text and ans_phrase not in ctx_text:
                return {
                    "type": "contradiction",
                    "description": f"Answer states '{ans_phrase}' which contradicts context '{ctx_phrase}'.",
                    "severity_score": 0.85,
                    "severity": "high",
                }
        return None

    def detect_missing_evidence(
        self, answer: str, context: list[dict], query: str
    ) -> dict | None:
        """Layer 2: Verify numeric claims and amounts in the answer exist in the context."""
        ctx_text = " ".join(c.get("content", "") for c in context)
        ctx_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", ctx_text))
        ans_numbers = re.findall(r"\b\d+(?:\.\d+)?\b", answer)

        for num in ans_numbers:
            if num not in ctx_numbers and num not in {"1", "2", "3"}:
                return {
                    "type": "missing_evidence",
                    "description": f"Numeric claim '{num}' in answer is not supported by retrieved context.",
                    "severity_score": 0.70,
                    "severity": "high",
                }
        return None

    def detect_temporal_inconsistency(
        self, answer: str, context: list[dict], query: str
    ) -> dict | None:
        """Layer 3: Verify dates and years in answer match retrieved context."""
        ctx_text = " ".join(c.get("content", "") for c in context)
        date_re = r"\b(?:\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2})\b"
        ans_dates = re.findall(date_re, answer)
        ctx_dates = set(re.findall(date_re, ctx_text))

        for d in ans_dates:
            if d not in ctx_dates:
                return {
                    "type": "temporal_inconsistency",
                    "description": f"Date '{d}' mentioned in answer not found in retrieved context.",
                    "severity_score": 0.75,
                    "severity": "high",
                }
        return None

    def detect_numerical_hallucinations(
        self, answer: str, context: list[dict], query: str
    ) -> dict | None:
        """Layer 4: Catch impossible percentages or malformed numeric bounds."""
        percentages = re.findall(r"(-?\d+(?:\.\d+)?)\s*%", answer)
        for pct in percentages:
            val = float(pct)
            if val < 0 or val > 100:
                return {
                    "type": "numerical_hallucination",
                    "description": f"Impossible percentage '{pct}%' detected.",
                    "severity_score": 0.90,
                    "severity": "critical",
                }
        return None

    def detect_entity_hallucinations(
        self, answer: str, context: list[dict], query: str
    ) -> dict | None:
        """Layer 5: Verify proper-noun entities in answer appear in context or query."""
        ctx_text = " ".join(c.get("content", "") for c in context)
        combined_ref = f"{ctx_text} {query}"
        proper_nouns = re.findall(r"\b[A-Z][a-z]{2,}\b", answer)

        for entity in proper_nouns:
            if entity not in _COMMON_CAPITALIZED and entity not in combined_ref:
                return {
                    "type": "entity_hallucination",
                    "description": f"Entity '{entity}' is not present in retrieved document context.",
                    "severity_score": 0.72,
                    "severity": "high",
                }
        return None
