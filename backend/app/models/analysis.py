"""Pydantic v2 schemas for multi-agent analysis and self-healing RAG queries."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=15)
    enable_self_healing: bool = True


class RetrievedChunkOut(BaseModel):
    chunk_id: int
    section: str
    content: str
    retrieval_score: float
    dense_score: float = 0.0
    bm25_score: float = 0.0
    source: str = "hybrid_mmr"


class SelfHealingTrace(BaseModel):
    iterations: int
    reformulated: bool
    reformulated_query: str | None = None
    hallucinations_detected: list[dict] = Field(default_factory=list)
    confidence_before: float
    confidence_after: float
    status: str


class QueryResponse(BaseModel):
    document_id: int
    query: str
    answer: str
    confidence: float
    hallucination_risk: str
    is_grounded: bool
    requires_review: bool
    retrieval_latency_ms: float
    retrieved_chunks: list[RetrievedChunkOut]
    self_healing: SelfHealingTrace
    cached: bool = False


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    document_id: int
    analysis_type: str
    result: dict
    confidence_score: float
    overall_risk_score: float
    hallucinations_caught: int
    execution_time: float
    created_at: datetime
