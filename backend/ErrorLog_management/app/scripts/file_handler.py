from pathlib import Path
from uuid import uuid4

import aiofiles
from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError

from app.exceptions.custom_exceptions import (
    ImageStorageError,
    ImageTooLargeError,
    InvalidImageError,
)
from app.core.config import settings

MAX_IMAGE_SIZE_BYTES = 2 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
CHUNK_SIZE = 1024 * 1024


def validate_image(upload_file: UploadFile) -> str:
    """Validate MIME type and return the safe extension."""
    content_type = (upload_file.content_type or "").casefold()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise InvalidImageError("Allowed image types are JPEG, PNG, and WebP")
    return ALLOWED_IMAGE_TYPES[content_type]


async def save_image(upload_file: UploadFile) -> tuple[str, int]:
    """Save one image under a random filename and return its relative path."""
    extension = validate_image(upload_file)
    upload_root = Path(settings.UPLOAD_DIR)
    upload_root.mkdir(parents=True, exist_ok=True)
    file_path = upload_root / f"{uuid4().hex}{extension}"
    relative_path = file_path.name
    size_bytes = 0

    try:
        async with aiofiles.open(file_path, "wb") as output:
            while chunk := await upload_file.read(CHUNK_SIZE):
                size_bytes += len(chunk)
                if size_bytes > MAX_IMAGE_SIZE_BYTES:
                    raise ImageTooLargeError
                await output.write(chunk)
    except ImageTooLargeError:
        await delete_image(relative_path)
        raise
    except OSError as exc:
        await delete_image(relative_path)
        raise ImageStorageError from exc

    try:
        with Image.open(upload_root / relative_path) as image:
            image.verify()
    except (
        UnidentifiedImageError,
        OSError,
        SyntaxError,
        ValueError,
        Image.DecompressionBombError,
    ) as exc:
        await delete_image(relative_path)
        raise InvalidImageError("Uploaded file is not a valid image") from exc

    return relative_path, size_bytes


async def delete_image(relative_path: str) -> None:
    """Delete a stored image by its relative filename."""
    upload_root = Path(settings.UPLOAD_DIR).resolve()
    path = (upload_root / relative_path).resolve()
    if upload_root not in path.parents:
        raise InvalidImageError("Invalid image path")
    try:
        path.unlink(missing_ok=True)
    except OSError as exc:
        raise ImageStorageError from exc
