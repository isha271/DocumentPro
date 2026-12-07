"""Document upload, listing, inspection, and deletion endpoints."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.config import get_settings
from app.database.models import Document, User
from app.database.session import get_db
from app.models.document import DocumentDetailResponse, DocumentResponse
from app.services.document_service import DocumentService
from app.utils.validators import validate_upload_file

router = APIRouter()
settings = get_settings()


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(default="contract"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DocumentResponse:
    """Upload a PDF, TXT, MD, or DOCX document, chunk it, and index it into Hybrid RAG."""
    raw_bytes = await file.read()
    validate_upload_file(
        filename=file.filename or "document.txt",
        size_bytes=len(raw_bytes),
    )
    doc_type = document_type if document_type in {"contract", "compliance", "financial"} else "contract"
    service = DocumentService(db)
    doc = service.create_document(
        user_id=current_user.id,
        filename=file.filename or "document.txt",
        raw_bytes=raw_bytes,
        document_type=doc_type,
    )
    return DocumentResponse.model_validate(doc)


@router.get("/list", response_model=list[DocumentResponse])
async def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[DocumentResponse]:
    """List all documents ordered by most recently uploaded."""
    docs = db.query(Document).order_by(Document.id.desc()).all()
    return [DocumentResponse.model_validate(d) for d in docs]


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DocumentDetailResponse:
    """Retrieve document metadata and extracted text preview."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    return DocumentDetailResponse(
        id=doc.id,
        user_id=doc.user_id,
        original_filename=doc.original_filename,
        document_type=doc.document_type,
        file_size=doc.file_size,
        page_count=doc.page_count,
        version=doc.version,
        status=doc.status,
        progress=doc.progress,
        current_stage=doc.current_stage,
        upload_date=doc.upload_date,
        content_preview=doc.content_text[:2500],
        chunk_count=len(doc.chunks),
    )


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    """Delete a document and its associated chunks, risks, and analyses."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    db.delete(doc)
    db.commit()
    return {"deleted": True, "document_id": document_id}
