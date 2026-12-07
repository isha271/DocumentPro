"""Input and file validation helpers."""

from pathlib import Path
from app.config import get_settings
from app.utils.exceptions import ValidationError


def validate_upload_file(filename: str, size_bytes: int) -> str:
    """Validate file extension and size; return normalized extension."""
    settings = get_settings()
    if not filename:
        raise ValidationError("Filename cannot be empty.")

    ext = Path(filename).suffix.lower().lstrip(".")
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise ValidationError(
            f"Unsupported file type '.{ext}'. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )

    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if size_bytes > max_bytes:
        raise ValidationError(
            f"File exceeds maximum size of {settings.MAX_FILE_SIZE_MB}MB."
        )
    if size_bytes == 0:
        raise ValidationError("Uploaded file is empty.")

    return ext
