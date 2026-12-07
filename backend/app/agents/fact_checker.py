"""Agent 3: FactCheckerAgent — grounds every risk claim against exact document evidence."""

import re
import time
from app.agents.error_handler import agent_retry
from app.rag.hallucination_detector import HallucinationDetector
from app.utils.logger import get_logger

logger = get_logger(__name__)


class FactCheckerAgent:
    """Verifies identified risks against the original document to eliminate hallucinations."""

    role = "Legal Fact Checker"

    def __init__(self) -> None:
        self.hallucination_detector = HallucinationDetector()

    @agent_retry(max_attempts=3)
    def verify_facts(
        self,
        risks: list[dict],
        original_document: str,
        extracted_clauses: dict,
    ) -> dict:
        """Cross-check every risk against source text and compute grounding confidence."""
        start = time.perf_counter()
        doc_lower = (original_document or "").lower()
        context_chunks = [
            {"content": c.get("content", ""), "section": c.get("title", "DOCUMENT")}
            for c in extracted_clauses.get("key_clauses", [])
        ] or [{"content": original_document[:4000], "section": "DOCUMENT"}]

        verified_risks: list[dict] = []
        hallucinations_detected: list[dict] = []

        for risk in risks:
            quote = risk.get("source_quote", "").strip()
            quote_tokens = set(re.findall(r"[a-z0-9]+", quote.lower()))
            doc_tokens = set(re.findall(r"[a-z0-9]+", doc_lower))

            overlap_ratio = (
                len(quote_tokens & doc_tokens) / len(quote_tokens)
                if quote_tokens
                else 0.0
            )
            exact_match = bool(quote and quote[:80].lower() in doc_lower)

            detection = self.hallucination_detector.detect_hallucinations(
                answer=risk.get("description", ""),
                context=context_chunks,
                query=risk.get("title", ""),
            )

            if (exact_match or overlap_ratio >= 0.75) and not detection["is_hallucination"]:
                confidence = round(0.96 if exact_match else max(0.84, overlap_ratio), 3)
                verified_risks.append(
                    {
                        **risk,
                        "confidence": confidence,
                        "supporting_evidence": quote,
                        "verification_status": "verified",
                    }
                )
            elif overlap_ratio >= 0.65:
                confidence = round(max(0.75, overlap_ratio - 0.05), 3)
                verified_risks.append(
                    {
                        **risk,
                        "confidence": confidence,
                        "supporting_evidence": quote,
                        "verification_status": "verified_with_review",
                    }
                )
            else:
                hallucinations_detected.append(
                    {
                        "risk_id": risk.get("risk_id"),
                        "title": risk.get("title"),
                        "reason": "Claim lacked sufficient verbatim grounding in source document.",
                        "issues": detection.get("detected_issues", []),
                    }
                )

        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        logger.info(
            "FactChecker verified %d risks, caught %d hallucinations in %.2fms",
            len(verified_risks),
            len(hallucinations_detected),
            latency_ms,
        )

        return {
            "agent": "FactChecker",
            "verified_risks": verified_risks,
            "hallucinations_detected": hallucinations_detected,
            "verification_rate": round(
                len(verified_risks) / max(1, len(risks)), 3
            ),
            "latency_ms": latency_ms,
        }
