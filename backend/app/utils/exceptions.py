"""Custom HTTP exceptions for DocumentPro API."""

from fastapi import HTTPException, status


class DocumentProcessingError(HTTPException):
    """Raised when document extraction, chunking, or indexing fails."""

    def __init__(self, detail: str):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ValidationError(HTTPException):
    """Raised when input payload or file format fails validation."""

    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=detail
        )


class HallucinationDetected(HTTPException):
    """Raised when an unrecoverable hallucination is flagged."""

    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Hallucination detected: {detail}",
        )
