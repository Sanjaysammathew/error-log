from io import BytesIO

import pytest
from fastapi import UploadFile
from PIL import Image
from starlette.datastructures import Headers

from app.exceptions.custom_exceptions import (
    ImageTooLargeError,
    InvalidImageError,
)
from app.scripts.file_handler import save_image, validate_image


def make_upload(content_type: str, data: bytes) -> UploadFile:
    return UploadFile(
        file=BytesIO(data),
        filename="client-name",
        headers=Headers({"content-type": content_type}),
    )


def valid_png() -> bytes:
    image = Image.new("RGB", (1, 1), color="red")
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def test_validate_rejects_disallowed_type():
    upload = make_upload("application/pdf", b"data")

    with pytest.raises(InvalidImageError):
        validate_image(upload)


def test_validate_accepts_supported_types():
    assert validate_image(make_upload("image/jpeg", b"data")) == ".jpg"
    assert validate_image(make_upload("image/png", b"data")) == ".png"
    assert validate_image(make_upload("image/webp", b"data")) == ".webp"


@pytest.mark.asyncio
async def test_save_image_uses_random_filename(monkeypatch, tmp_path):
    monkeypatch.setattr("app.scripts.file_handler.settings.UPLOAD_DIR", str(tmp_path))
    image_data = valid_png()
    upload = make_upload("image/png", image_data)

    relative_path, size = await save_image(upload)

    assert relative_path.endswith(".png")
    assert relative_path != "client-name"
    assert size == len(image_data)
    assert (tmp_path / relative_path).is_file()


@pytest.mark.asyncio
async def test_save_image_rejects_more_than_2_mb(monkeypatch, tmp_path):
    monkeypatch.setattr("app.scripts.file_handler.settings.UPLOAD_DIR", str(tmp_path))
    upload = make_upload("image/jpeg", b"x" * (2 * 1024 * 1024 + 1))

    with pytest.raises(ImageTooLargeError):
        await save_image(upload)


@pytest.mark.asyncio
async def test_save_image_rejects_non_image_payload(monkeypatch, tmp_path):
    monkeypatch.setattr("app.scripts.file_handler.settings.UPLOAD_DIR", str(tmp_path))
    upload = make_upload("image/png", b"not actually a png")

    with pytest.raises(InvalidImageError, match="not a valid image"):
        await save_image(upload)

    assert list(tmp_path.iterdir()) == []
