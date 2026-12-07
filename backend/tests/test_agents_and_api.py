"""Integration tests for 6-agent orchestrator, DocumentService, and AnalysisService."""

from app.agents.orchestrator import MultiAgentOrchestrator
from app.api.auth import get_or_create_demo_user
from app.database.session import SessionLocal, init_db
from app.services.analysis_service import AnalysisService
from app.services.document_service import DocumentService
from app.services.seed_data import seed_initial_corpus


def test_six_agent_orchestrator():
    orchestrator = MultiAgentOrchestrator()
    doc_text = """
    MASTER AGREEMENT
    Between Alpha Corp ("Buyer") and Beta Cloud Inc. ("Vendor"), effective January 10, 2026.
    Payment is due Net 90 days. Total contract value is $1,200,000.
    Customer provides unlimited liability for third-party claims.
    Provider maintains SOC 2 Type II certification and AES-256 encryption.
    """
    result = orchestrator.analyze_document(doc_text, document_type="contract")
    assert result["status"] == "completed"
    assert len(result["agent_trace"]) == 6
    assert result["overall_confidence"] > 0.7
    assert result["risks"]["overall_risk_score"] > 0.0
    assert "decision" in result["report"]


def test_end_to_end_upload_analyze_and_query():
    init_db()
    db = SessionLocal()
    try:
        seed_initial_corpus(db)
        user = get_or_create_demo_user(db)
        doc_service = DocumentService(db)
        analysis_service = AnalysisService(db)

        content = (
            b"VENDOR AGREEMENT\nEffective 2026-04-01.\n"
            b"Payment is due within Net 60 days. Total value $450,000.\n"
            b"Provider maintains GDPR and ISO 27001 controls with 24 hours breach notification."
        )
        doc = doc_service.create_document(
            user_id=user.id,
            filename="test_vendor_contract.txt",
            raw_bytes=content,
            document_type="contract",
        )
        assert doc.id is not None
        assert doc.status == "indexed"

        analysis = analysis_service.run_multi_agent_analysis(
            document_id=doc.id, user_id=user.id
        )
        assert analysis.confidence_score > 0.7
        assert len(analysis.result["agent_trace"]) == 6

        q_res = analysis_service.query_document_rag(
            document_id=doc.id,
            query="What are the payment terms?",
            top_k=3,
            enable_self_healing=True,
        )
        assert q_res["is_grounded"] is True
        assert q_res["retrieval_latency_ms"] >= 0

        hal_res = analysis_service.query_document_rag(
            document_id=doc.id,
            query="What are the payment terms?",
            top_k=3,
            enable_self_healing=True,
            inject_hallucination_demo=True,
        )
        assert len(hal_res["self_healing"]["hallucinations_detected"]) >= 1
    finally:
        db.close()
