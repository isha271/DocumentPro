"""Pydantic v2 schemas for documents."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    original_filename: str
    file_size: int
    page_count: int
    document_type: str
    version: int
    status: str
    progress: float
    current_stage: str
    upload_date: datetime


class DocumentDetailResponse(DocumentResponse):
    chunk_count: int = 0
    content_preview: str = ""


class SampleDocumentRequest(BaseModel):
    sample_id: str = Field(..., pattern="^(msa_enterprise|series_b_term_sheet|gdpr_dpa)$")
