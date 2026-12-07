"""Document ingestion, text extraction, chunking, and Hybrid RAG indexing service."""

import hashlib
import io
from pathlib import Path
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.models import AuditLog, Document, DocumentChunk
from app.rag.bm25_retriever import BM25Retriever
from app.rag.document_chunker import DocumentChunker
from app.rag.embedder import DocumentEmbedder
from app.rag.hybrid_retriever import HybridRetriever
from app.rag.vector_store import DenseVectorStore
from app.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()

# In-memory index registry keyed by document_id for sub-50ms hybrid retrieval
_INDEX_REGISTRY: dict[int, dict] = {}


class DocumentService:
    """Handles document upload, text extraction, chunking, and vector/BM25 indexing."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.chunker = DocumentChunker(
            chunk_size=settings.CHUNK_SIZE,
            overlap=settings.CHUNK_OVERLAP,
        )

    @staticmethod
    def extract_text_from_bytes(filename: str, raw_bytes: bytes) -> tuple[str, int]:
        """Extract UTF-8 text and page count from PDF, TXT, MD, or DOCX bytes."""
        ext = Path(filename).suffix.lower()
        if ext == ".pdf":
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages = [page.extract_text() or "" for page in reader.pages]
            text = "\n\n".join(pages).strip()
            return text, max(1, len(reader.pages))
        text = raw_bytes.decode("utf-8", errors="replace").strip()
        estimated_pages = max(1, len(text) // 2500 + 1)
        return text, estimated_pages

    def create_document(
        self,
        user_id: int,
        filename: str,
        raw_bytes: bytes,
        document_type: str = "contract",
    ) -> Document:
        """Save uploaded file, extract text, persist Document + chunks, and build Hybrid index."""
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)

        digest = hashlib.sha256(raw_bytes).hexdigest()[:12]
        safe_name = f"{digest}_{Path(filename).name}"
        file_path = upload_dir / safe_name
        file_path.write_bytes(raw_bytes)

        text, page_count = self.extract_text_from_bytes(filename, raw_bytes)
        if not text:
            text = f"Document {filename} uploaded with empty extractable text."

        doc = Document(
            user_id=user_id,
            original_filename=Path(filename).name,
            file_path=str(file_path),
            file_size=len(raw_bytes),
            page_count=page_count,
            document_type=document_type,
            content_text=text,
            status="indexed",
            progress=10.0,
            current_stage="indexed",
        )
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)

        self.index_document(doc)

        self.db.add(
            AuditLog(
                user_id=user_id,
                action="DOCUMENT_UPLOADED",
                document_id=doc.id,
                details={"filename": doc.original_filename, "pages": page_count, "size_bytes": len(raw_bytes)},
            )
        )
        self.db.commit()
        return doc

    def index_document(self, doc: Document) -> HybridRetriever:
        """Chunk document, persist DocumentChunk rows, and build Dense+BM25 HybridRetriever."""
        if doc.id in _INDEX_REGISTRY:
            return _INDEX_REGISTRY[doc.id]["hybrid"]

        chunks = self.chunker.chunk_document(
            doc.content_text,
            metadata={"document_id": doc.id, "filename": doc.original_filename},
        )
        if not chunks:
            chunks = [{"chunk_id": 0, "section": "DOCUMENT", "content": doc.content_text[:2000], "page_number": 1, "char_offset": 0}]

        # Persist chunks if not already stored
        existing_count = (
            self.db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).count()
        )
        if existing_count == 0:
            for c in chunks:
                self.db.add(
                    DocumentChunk(
                        document_id=doc.id,
                        chunk_number=c["chunk_id"],
                        section_title=c.get("section", "DOCUMENT")[:250],
                        content=c["content"],
                        page_number=c.get("page_number", 1),
                        char_offset=c.get("char_offset", 0),
                    )
                )
            self.db.commit()

        embedder = DocumentEmbedder()
        embeddings = embedder.fit_transform_chunks(chunks)
        dense_store = DenseVectorStore()
        dense_store.build(embeddings, chunks)

        bm25 = BM25Retriever()
        bm25.build_index(chunks)

        hybrid = HybridRetriever(dense_store=dense_store, bm25_retriever=bm25)
        _INDEX_REGISTRY[doc.id] = {
            "hybrid": hybrid,
            "embedder": embedder,
            "chunks": chunks,
        }
        logger.info("Indexed document %d (%s) with %d chunks.", doc.id, doc.original_filename, len(chunks))
        return hybrid

    def get_retriever_and_embedder(self, doc: Document) -> tuple[HybridRetriever, DocumentEmbedder]:
        """Return cached (HybridRetriever, DocumentEmbedder) for a document, building if needed."""
        if doc.id not in _INDEX_REGISTRY:
            self.index_document(doc)
        entry = _INDEX_REGISTRY[doc.id]
        return entry["hybrid"], entry["embedder"]
