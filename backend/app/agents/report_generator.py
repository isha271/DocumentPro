"""Agent 6: ReportGeneratorAgent — compiles final executive decision & negotiation report."""

import time
from datetime import datetime, timezone
from app.agents.error_handler import agent_retry
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ReportGeneratorAgent:
    """Synthesizes outputs from all upstream agents into an audit-ready executive report."""

    role = "Executive Report Architect"

    @agent_retry(max_attempts=3)
    def generate_report(
        self,
        extraction: dict,
        risks: dict,
        verification: dict,
        compliance: dict,
        explanations: dict,
    ) -> dict:
        """Build final executive scorecard, decision recommendation, and negotiation playbook."""
        start = time.perf_counter()

        overall_risk = risks.get("overall_risk_score", 0.0)
        compliance_score = compliance.get("compliance_score", 0.0)
        verified_list = verification.get("verified_risks", [])

        if overall_risk >= 7.5:
            decision = "HOLD — NEGOTIATE REDLINES"
            decision_tier = "redline_required"
        elif overall_risk >= 4.5:
            decision = "CONDITIONAL APPROVAL"
            decision_tier = "conditional"
        else:
            decision = "APPROVED FOR EXECUTION"
            decision_tier = "approved"

        avg_confidence = (
            round(
                sum(r.get("confidence", 0.9) for r in verified_list) / len(verified_list),
                3,
            )
            if verified_list
            else 0.95
        )

        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        return {
            "agent": "ReportGenerator",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "decision": decision,
            "decision_tier": decision_tier,
            "executive_summary": explanations.get("executive_summary", ""),
            "scorecard": {
                "overall_risk_score": overall_risk,
                "compliance_score": compliance_score,
                "grounding_confidence": avg_confidence,
                "clauses_analyzed": len(extraction.get("key_clauses", [])),
                "verified_risks_count": len(verified_list),
                "hallucinations_prevented": len(verification.get("hallucinations_detected", [])),
            },
            "parties": extraction.get("parties", []),
            "key_dates": extraction.get("dates", []),
            "monetary_exposure": extraction.get("monetary_values", []),
            "top_action_items": explanations.get("action_items", []),
            "latency_ms": latency_ms,
        }
