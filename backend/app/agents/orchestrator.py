"""MultiAgentOrchestrator — coordinates all 6 specialized agents with telemetry & live progress."""

import time
from typing import Callable
from app.agents.compliance_validator import ComplianceValidatorAgent
from app.agents.document_analyzer import DocumentAnalyzerAgent
from app.agents.explainability_agent import ExplainabilityAgent
from app.agents.fact_checker import FactCheckerAgent
from app.agents.report_generator import ReportGeneratorAgent
from app.agents.risk_detector import RiskDetectorAgent
from app.utils.logger import get_logger

logger = get_logger(__name__)


class MultiAgentOrchestrator:
    """Sequential 6-agent pipeline: Analyze -> Risk -> FactCheck -> Compliance -> Explain -> Report."""

    def __init__(self) -> None:
        self.doc_analyzer = DocumentAnalyzerAgent()
        self.risk_detector = RiskDetectorAgent()
        self.fact_checker = FactCheckerAgent()
        self.compliance_validator = ComplianceValidatorAgent()
        self.explainability = ExplainabilityAgent()
        self.report_generator = ReportGeneratorAgent()

    def analyze_document(
        self,
        document_content: str,
        document_type: str = "contract",
        progress_callback: Callable[[str, float, str], None] | None = None,
    ) -> dict:
        """Execute the full 6-agent pipeline and emit real-time stage progress."""
        pipeline_start = time.perf_counter()
        agent_trace: list[dict] = []

        def _notify(stage: str, pct: float, detail: str) -> None:
            if progress_callback:
                progress_callback(stage, pct, detail)

        try:
            _notify("DocumentAnalyzer", 15.0, "Extracting parties, dates, and structured clauses...")
            extraction = self.doc_analyzer.analyze(document_content, document_type)
            agent_trace.append({"agent": "DocumentAnalyzer", "status": "completed", "latency_ms": extraction["latency_ms"]})

            _notify("RiskDetector", 32.0, "Scanning clauses for legal, financial, and SLA risks...")
            risks = self.risk_detector.detect_risks(extraction, document_type)
            agent_trace.append({"agent": "RiskDetector", "status": "completed", "latency_ms": risks["latency_ms"]})

            _notify("FactChecker", 52.0, "Verifying every risk claim against verbatim document quotes...")
            verification = self.fact_checker.verify_facts(
                risks.get("risks", []), document_content, extraction
            )
            agent_trace.append({"agent": "FactChecker", "status": "completed", "latency_ms": verification["latency_ms"]})

            _notify("ComplianceValidator", 68.0, "Auditing GDPR, SOC 2, HIPAA, SOX, and ISO 27001 coverage...")
            compliance = self.compliance_validator.validate(document_content, document_type)
            agent_trace.append({"agent": "ComplianceValidator", "status": "completed", "latency_ms": compliance["latency_ms"]})

            _notify("ExplainabilityAgent", 84.0, "Translating technical findings into executive action items...")
            explanations = self.explainability.generate_explanations(
                verification.get("verified_risks", []), document_type
            )
            agent_trace.append({"agent": "ExplainabilityAgent", "status": "completed", "latency_ms": explanations["latency_ms"]})

            _notify("ReportGenerator", 96.0, "Compiling audit-ready executive scorecard and decision...")
            report = self.report_generator.generate_report(
                extraction, risks, verification, compliance, explanations
            )
            agent_trace.append({"agent": "ReportGenerator", "status": "completed", "latency_ms": report["latency_ms"]})

            total_seconds = round(time.perf_counter() - pipeline_start, 3)
            overall_confidence = report["scorecard"]["grounding_confidence"]
            hallucinations_count = len(verification.get("hallucinations_detected", []))

            _notify("Completed", 100.0, f"All 6 agents completed in {total_seconds}s")

            return {
                "status": "completed",
                "execution_time_seconds": total_seconds,
                "overall_confidence": overall_confidence,
                "overall_risk_score": risks.get("overall_risk_score", 0.0),
                "hallucinations_detected": hallucinations_count,
                "agent_trace": agent_trace,
                "extraction": extraction,
                "risks": risks,
                "verification": verification,
                "compliance": compliance,
                "explanations": explanations,
                "report": report,
            }
        except Exception as exc:
            logger.exception("Multi-agent pipeline failed: %s", exc)
            return {
                "status": "failed",
                "error": str(exc),
                "agent_trace": agent_trace,
            }
