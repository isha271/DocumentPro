"""Agent 2: RiskDetectorAgent — identifies legal, financial, and operational risks from clauses."""

import re
import time
from app.agents.error_handler import agent_retry
from app.utils.logger import get_logger

logger = get_logger(__name__)

_RISK_RULES: list[dict] = [
    {
        "category": "liability",
        "pattern": r"unlimited\s+liabilit|uncapped\s+liabilit|no\s+cap\s+on\s+liabilit|indemnif.*all\s+claims",
        "level": "critical",
        "score": 9.2,
        "title": "Uncapped or Broad Indemnification / Liability Exposure",
        "impact": "Exposes the organization to unbounded financial damages beyond contract value.",
        "recommendation": "Negotiate a mutual liability cap equal to 12 months of fees paid.",
    },
    {
        "category": "payment_terms",
        "pattern": r"net\s*(?:60|90|120)|within\s*(?:60|90|120)\s*days|late.*(?:2%|3%|1\.5%)|non-refundable",
        "level": "high",
        "score": 7.6,
        "title": "Unfavorable Payment Terms or Steep Late-Payment Penalties",
        "impact": "Extends working capital cycle or introduces compounding interest penalties.",
        "recommendation": "Standardize payment window to Net 30 and cap late interest at 1.0% monthly.",
    },
    {
        "category": "termination",
        "pattern": r"auto-?renew|automatic\s+renewal|sole\s+discretion.*terminat|without\s+cause.*(?:90|180)\s*days|early\s+termination\s+fee",
        "level": "high",
        "score": 7.4,
        "title": "Restrictive Termination or Lock-In Auto-Renewal Clause",
        "impact": "Creates multi-year lock-in risk or asymmetric termination rights.",
        "recommendation": "Require explicit written renewal consent and 30-day termination for convenience.",
    },
    {
        "category": "data_privacy",
        "pattern": r"third[- ]party\s+subprocessors|cross-?border\s+transfer|no\s+encryption|breach\s+notification.*(?:72\s+hours|7\s+days|30\s+days)",
        "level": "high",
        "score": 8.0,
        "title": "Data Governance & Breach Notification Exposure",
        "impact": "Delayed breach reporting or unapproved subprocessor transfers risk GDPR/SOC2 non-compliance.",
        "recommendation": "Enforce 24-hour breach notification SLA and pre-approved subprocessor list.",
    },
    {
        "category": "intellectual_property",
        "pattern": r"perpetual,\s*irrevocable|assigns\s+all\s+right|work\s+made\s+for\s+hire|background\s+ip",
        "level": "medium",
        "score": 5.8,
        "title": "Broad IP Assignment or Perpetual License Grant",
        "impact": "May inadvertently transfer ownership of proprietary pre-existing tooling or models.",
        "recommendation": "Carve out Background IP explicitly and limit license to deliverables only.",
    },
    {
        "category": "sla_operations",
        "pattern": r"99\.0%|99\.5%|best\s+efforts|sole\s+remedy.*service\s+credit|no\s+warranty|as[- ]is",
        "level": "medium",
        "score": 5.4,
        "title": "Weak SLA Guarantees or 'As-Is' Warranty Disclaimer",
        "impact": "Service credits alone may not compensate for critical production downtime.",
        "recommendation": "Increase uptime SLA to 99.95% with chronic-failure termination rights.",
    },
    {
        "category": "governing_law",
        "pattern": r"binding\s+arbitration|waive.*jury\s+trial|class\s+action\s+waiver",
        "level": "low",
        "score": 3.5,
        "title": "Mandatory Arbitration & Jury Waiver Provision",
        "impact": "Limits litigation venue flexibility in the event of a commercial dispute.",
        "recommendation": "Confirm acceptable jurisdiction with legal counsel prior to execution.",
    },
]


class RiskDetectorAgent:
    """Evaluates extracted clauses to identify legal, financial, and operational risks."""

    role = "Risk Management Specialist"

    @agent_retry(max_attempts=3)
    def detect_risks(self, extracted_clauses: dict, document_type: str = "contract") -> dict:
        """Analyze extracted clauses and return scored, categorized risks."""
        start = time.perf_counter()
        clauses = extracted_clauses.get("key_clauses", [])
        risks: list[dict] = []
        seen_titles: set[str] = set()

        for clause in clauses:
            content = clause.get("content", "")
            for rule in _RISK_RULES:
                if re.search(rule["pattern"], content, re.IGNORECASE):
                    if rule["title"] in seen_titles:
                        continue
                    seen_titles.add(rule["title"])
                    risks.append(
                        {
                            "risk_id": f"RSK-{len(risks) + 1:03d}",
                            "clause_id": clause.get("clause_id", "CL-000"),
                            "category": rule["category"],
                            "level": rule["level"],
                            "severity_score": rule["score"],
                            "title": rule["title"],
                            "description": f"Detected in {clause.get('title', 'clause')}: {content[:220]}...",
                            "source_quote": content[:320],
                            "impact": rule["impact"],
                            "recommendation": rule["recommendation"],
                        }
                    )

        # Ensure at least one baseline informational finding if document is clean
        if not risks and clauses:
            first = clauses[0]
            risks.append(
                {
                    "risk_id": "RSK-001",
                    "clause_id": first.get("clause_id", "CL-001"),
                    "category": "general_review",
                    "level": "low",
                    "severity_score": 2.4,
                    "title": "Standard Commercial Terms — Routine Legal Sign-Off",
                    "description": f"No critical anomalies detected; standard terms observed in {first.get('title', 'document')}.",
                    "source_quote": first.get("content", "")[:280],
                    "impact": "Minimal operational or financial exposure.",
                    "recommendation": "Proceed with standard executive sign-off.",
                }
            )

        overall_score = round(
            min(10.0, sum(r["severity_score"] for r in risks) / max(1, len(risks))),
            2,
        )
        critical_issues = [r for r in risks if r["level"] in {"critical", "high"}]
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        logger.info(
            "RiskDetector identified %d risks (overall_score=%.2f) in %.2fms",
            len(risks),
            overall_score,
            latency_ms,
        )

        return {
            "agent": "RiskDetector",
            "document_type": document_type,
            "risks": risks,
            "overall_risk_score": overall_score,
            "critical_count": len(critical_issues),
            "latency_ms": latency_ms,
        }
