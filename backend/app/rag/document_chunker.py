"""Structure-aware legal and financial document chunker."""

import re
from app.utils.logger import get_logger

logger = get_logger(__name__)

_SECTION_RE = re.compile(
    r"^(?:#{1,6}\s+.+|(?:ARTICLE|SECTION|CLAUSE)\s+[IVX\d]+[\.\:\-\s].*|\d+(?:\.\d+)*\.\s+[A-Z][A-Za-z\s,&\-]+|[A-Z][A-Z\s,&\-]{4,})$"
)


class DocumentChunker:
    """Intelligently chunks documents while preserving legal sections and overlap."""

    def __init__(self, chunk_size: int = 256, overlap: int = 64) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap
        # Approximate 4 characters per token
        self.max_chars = max(400, chunk_size * 4)
        self.overlap_chars = max(80, overlap * 4)

    def chunk_document(
        self, document_content: str, metadata: dict | None = None
    ) -> list[dict]:
        """Split document into structure-aware overlapping chunks."""
        if not document_content or not document_content.strip():
            return []

        sections = self._identify_sections(document_content)
        chunks: list[dict] = []
        chunk_id = 0
        running_offset = 0

        for section_name, section_content in sections:
            paragraphs = [
                p.strip() for p in re.split(r"\n\s*\n", section_content) if p.strip()
            ]
            current_chunk = ""

            for para in paragraphs:
                candidate = f"{current_chunk}\n\n{para}".strip() if current_chunk else para
                if len(candidate) > self.max_chars and current_chunk:
                    chunks.append(
                        {
                            "chunk_id": chunk_id,
                            "section": section_name,
                            "content": current_chunk.strip(),
                            "page_number": max(1, (running_offset // 2800) + 1),
                            "char_offset": running_offset,
                            "metadata": metadata or {},
                        }
                    )
                    chunk_id += 1
                    running_offset += len(current_chunk)
                    tail = current_chunk[-self.overlap_chars :].strip()
                    current_chunk = f"{tail}\n\n{para}".strip() if tail else para
                else:
                    current_chunk = candidate

            if current_chunk.strip():
                chunks.append(
                    {
                        "chunk_id": chunk_id,
                        "section": section_name,
                        "content": current_chunk.strip(),
                        "page_number": max(1, (running_offset // 2800) + 1),
                        "char_offset": running_offset,
                        "metadata": metadata or {},
                    }
                )
                chunk_id += 1
                running_offset += len(current_chunk)

        logger.info("Created %d structure-aware chunks.", len(chunks))
        return chunks

    def _identify_sections(self, document: str) -> list[tuple[str, str]]:
        """Detect logical section headers in contracts and financial filings."""
        sections: list[tuple[str, str]] = []
        current_section = "PREAMBLE"
        current_lines: list[str] = []

        for line in document.splitlines():
            stripped = line.strip()
            if stripped and len(stripped) < 120 and _SECTION_RE.match(stripped):
                if current_lines and "\n".join(current_lines).strip():
                    sections.append((current_section, "\n".join(current_lines).strip()))
                current_section = stripped.lstrip("#").strip()
                current_lines = []
            else:
                current_lines.append(line)

        if current_lines and "\n".join(current_lines).strip():
            sections.append((current_section, "\n".join(current_lines).strip()))

        if not sections:
            sections.append(("DOCUMENT", document.strip()))

        return sections
