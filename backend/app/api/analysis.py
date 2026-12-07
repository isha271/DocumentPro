"""Multi-agent analysis & Self-Healing Hybrid RAG Q&A endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.database.models import AnalysisResult, Document, RiskAssessment, User
from app.database.session import get_db
from app.models.analysis import AnalysisResponse, QueryRequest, QueryResponse
from app.services.analysis_service import AnalysisService

router = APIRouter()


@router.post("/{document_id}/run", response_model=AnalysisResponse)
async def run_analysis(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AnalysisResponse:
    """Execute the 6-agent pipeline on a document and return the verified report."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    service = AnalysisService(db)
    result = service.run_multi_agent_analysis(document_id=document_id, user_id=current_user.id)
    return AnalysisResponse.model_validate(result)


@router.get("/{document_id}/latest", response_model=AnalysisResponse)
async def get_latest_analysis(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AnalysisResponse:
    """Fetch the latest 6-agent analysis report for a document."""
    analysis = (
        db.query(AnalysisResult)
        .filter(AnalysisResult.document_id == document_id)
        .order_by(AnalysisResult.id.desc())
        .first()
    )
    if not analysis:
        raise HTTPException(status_code=404, detail="No analysis found for this document.")
    return AnalysisResponse.model_validate(analysis)


@router.get("/{document_id}/risks")
async def get_document_risks(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[dict]:
    """Return normalized risk assessments for a document."""
    risks = (
        db.query(RiskAssessment)
        .filter(RiskAssessment.document_id == document_id)
        .order_by(RiskAssessment.id.asc())
        .all()
    )
    return [
        {
            "id": r.id,
            "category": r.risk_category,
            "level": r.risk_level,
            "description": r.description,
            "supporting_quote": r.supporting_quote,
            "confidence": r.confidence,
            "verification_status": r.verification_status,
            "recommendation": r.recommendation,
        }
        for r in risks
    ]


@router.post("/{document_id}/query", response_model=QueryResponse)
async def query_document(
    document_id: int,
    payload: QueryRequest,
    inject_hallucination_demo: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QueryResponse:
    """Query a document using Hybrid DPR+BM25+MMR RAG with 5-Layer Self-Healing."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    service = AnalysisService(db)
    res = service.query_document_rag(
        document_id=document_id,
        query=payload.query,
        top_k=payload.top_k,
        enable_self_healing=payload.enable_self_healing,
        inject_hallucination_demo=inject_hallucination_demo,
    )
    return QueryResponse(**res)
