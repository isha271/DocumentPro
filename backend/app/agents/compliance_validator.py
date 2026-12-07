"""Agent 4: ComplianceValidatorAgent — checks enterprise documents against regulatory frameworks."""

import re
import time
from app.agents.error_handler import agent_retry
from app.utils.logger import get_logger

logger = get_logger(__name__)

_FRAMEWORKS: list[dict] = [
    {
        "framework": "GDPR",
        "full_name": "General Data Protection Regulation",
        "required_signals": [r"gdpr|data\s+protection|personal\s+data|data\s+processing", r"breach|notification|72\s+hours|24\s+hours"],
        "risk_note": "Ensure explicit Data Processing Addendum (DPA) and 24-72h breach notification SLA.",
    },
    {
        "framework": "SOC 2 Type II",
        "full_name": "AICPA Trust Services Criteria",
        "required_signals": [r"soc\s*2|audit|security\s+controls|encryption", r"confidential|access\s+control|aes-?256|tls"],
        "risk_note": "Require annual SOC 2 Type II attestation and encryption at rest/in transit.",
    },
    {
        "framework": "HIPAA",
        "full_name": "Health Insurance Portability & Accountability Act",
        "required_signals": [r"hipaa|phi|protected\s+health|baa|business\s+associate"],
        "risk_note": "Execute Business Associate Agreement (BAA) if Protected Health Information is processed.",
    },
    {
        "framework": "SOX",
        "full_name": "Sarbanes-Oxley Financial Controls",
        "required_signals": [r"audit\s+trail|financial|invoice|internal\s+controls|retention"],
        "risk_note": "Maintain immutable audit trails and 7-year financial record retention.",
    },
    {
        "framework": "ISO 27001",
        "full_name": "Information Security Management System",
        "required_signals": [r"iso\s*27001|information\s+security|incident\s+response|disaster\s+recovery"],
        "risk_note": "Verify ISO 27001 certification and annual disaster recovery testing.",
    },
]


class ComplianceValidatorAgent:
    """Validates document coverage across GDPR, SOC 2, HIPAA, SOX, and ISO 27001."""

    role = "Regulatory Compliance Auditor"

    @agent_retry(max_attempts=3)
    def validate(self, document_content: str, document_type: str = "contract") -> dict:
        """Evaluate regulatory compliance posture against enterprise frameworks."""
        start = time.perf_counter()
        text_lower = (document_content or "").lower()

        checks: list[dict] = []
        passed_count = 0

        for fw in _FRAMEWORKS:
            matched = sum(1 for sig in fw["required_signals"] if re.search(sig, text_lower))
            total = len(fw["required_signals"])
            ratio = matched / total
            if ratio >= 1.0:
                status = "compliant"
                passed_count += 1
            elif ratio > 0:
                status = "partial"
                passed_count += 0.5
            else:
                status = "review_required"

            checks.append(
                {
                    "framework": fw["framework"],
                    "full_name": fw["full_name"],
                    "status": status,
                    "coverage_pct": round(ratio * 100, 1),
                    "recommendation": fw["risk_note"],
                }
            )

        compliance_score = round((passed_count / len(_FRAMEWORKS)) * 100, 1)
        latency_ms = round((time.perf_counter() - start) * 1000, 2)

        logger.info(
            "ComplianceValidator scored %.1f%% across %d frameworks in %.2fms",
            compliance_score,
            len(_FRAMEWORKS),
            latency_ms,
        )

        return {
            "agent": "ComplianceValidator",
            "document_type": document_type,
            "compliance_score": compliance_score,
            "frameworks": checks,
            "latency_ms": latency_ms,
        }
