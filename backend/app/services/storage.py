import re
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}


def _sanitize_filename(filename: str) -> str:
    base = Path(filename or "document.pdf").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned[:100] or "document.pdf"


async def save_private_kyc_file(hotel_id: str, upload: UploadFile) -> str:
    """
    Saves a sensitive KYC document outside any public static directory.
    Returns an opaque storage key (e.g. '<hotel_id>/<uuid>_pan.pdf').
    In staging/production, swap this implementation to Cloudflare R2 signed uploads.
    """
    safe_name = _sanitize_filename(upload.filename or "document.pdf")
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported file type '{ext}'. Allowed: PDF, JPG, JPEG, PNG.",
        )

    content = await upload.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if not content:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Uploaded file is empty.")
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.MAX_UPLOAD_MB} MB limit.",
        )

    storage_key = f"{hotel_id}/{uuid.uuid4().hex}_{safe_name}"
    target_path = Path(settings.LOCAL_UPLOAD_DIR).resolve() / storage_key
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(content)
    return storage_key


def resolve_private_kyc_path(storage_key: str) -> Path:
    root = Path(settings.LOCAL_UPLOAD_DIR).resolve()
    candidate = (root / storage_key).resolve()
    if root not in candidate.parents or not candidate.is_file():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored document file not found.")
    return candidate
