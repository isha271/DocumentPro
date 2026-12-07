"""Agent 5: ExplainabilityAgent — translates technical risk findings into executive insights."""

import time
from app.agents.error_handler import agent_retry
from app.utils.logger import get_logger

logger = get_logger(__name__)

_PRIORITY_MAP = {"critical": 1, "high": 2, "medium": 3, "low": 4}


class ExplainabilityAgent:
    """Converts verified legal/technical findings into clear executive business narratives."""

    role = "Business Analyst & Communicator"

    @agent_retry(max_attempts=3)
    def generate_explanations(
        self, verified_risks: list[dict], document_type: str = "contract"
    ) -> dict:
        """Produce executive summary, plain-English risk explanations, and prioritized actions."""
        start = time.perf_counter()

        risk_explanations: list[dict] = []
        action_items: list[str] = []

        sorted_risks = sorted(
            verified_risks,
            key=lambda r: _PRIORITY_MAP.get(r.get("level", "low"), 5),
        )

        for r in sorted_risks:
            level = r.get("level", "medium")
            risk_explanations.append(
                {
                    "risk_id": r.get("risk_id"),
                    "risk": r.get("title", "Identified Risk"),
                    "severity": level,
                    "confidence": r.get("confidence", 0.9),
                    "why_it_matters": r.get("impact", "Impacts commercial or compliance posture."),
                    "recommendation": r.get("recommendation", "Review with legal counsel."),
                    "priority": _PRIORITY_MAP.get(level, 4),
                    "supporting_quote": r.get("supporting_evidence", ""),
                }
            )
            rec = r.get("recommendation")
            if rec and rec not in action_items:
                action_items.append(rec)

        critical_high = [r for r in sorted_risks if r.get("level") in {"critical", "high"}]
        if critical_high:
            summary = (
                f"This {document_type} contains {len(sorted_risks)} verified risk findings, "
                f"including {len(critical_high)} high/critical-severity exposure(s) requiring "
                f"redline negotiation before signature. Primary focus: {critical_high[0].get('title')}."
            )
        else:
            summary = (
                f"This {document_type} exhibits low commercial risk across {len(sorted_risks)} "
                f"verified provision(s) and is ready for standard executive sign-off."
            )

        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        logger.info("ExplainabilityAgent generated %d explanations in %.2fms", len(risk_explanations), latency_ms)

        return {
            "agent": "ExplainabilityAgent",
            "executive_summary": summary,
            "risk_explanations": risk_explanations,
            "action_items": action_items[:6],
            "latency_ms": latency_ms,
        }
