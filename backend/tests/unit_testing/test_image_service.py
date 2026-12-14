from datetime import datetime, timezone
from io import BytesIO
from unittest.mock import AsyncMock

import pytest
from fastapi import UploadFile
from PIL import Image
from starlette.datastructures import Headers

from app.exceptions.custom_exceptions import (
    ImageTooLargeError,
    InvalidImageError,
)
from app.models.enums import TicketStatus, UserRole
from app.models.error_ticket import ErrorTickets
from app.models.user import user
from app.repositories.interfaces.ticket_interface import TicketInterface
from app.scripts.file_handler import save_image, validate_image
from app.services.ticket_image_service import TicketImageService
from app.services.ticket_service import TicketService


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


@pytest.mark.asyncio
async def test_image_upload_records_latest_activity(monkeypatch):
    employee = user(id=3, role=UserRole.EMPLOYEE, is_active=True)
    ticket = ErrorTickets(
        id=10,
        title="Printer issue",
        status=TicketStatus.OPEN,
        created_by_id=3,
        assigned_admin_id=1,
        last_activity_at=datetime.now(timezone.utc),
    )
    repository = AsyncMock(spec=TicketInterface)
    repository.save_ticket.side_effect = lambda saved_ticket, _: saved_ticket
    ticket_service = AsyncMock(spec=TicketService)
    ticket_service.get_ticket_by_id.return_value = ticket

    async def fake_save_image(_upload):
        return "ticket-image.png", 100

    monkeypatch.setattr(
        "app.services.ticket_image_service.save_image", fake_save_image
    )
    image_service = TicketImageService(repository, ticket_service)

    await image_service.upload_image(
        10, make_upload("image/png", valid_png()), employee, employee.id
    )

    assert ticket.last_activity_type == "image_uploaded"
    assert ticket.last_activity_by_id == employee.id
    assert ticket.last_activity_by == employee
    repository.save_ticket.assert_awaited_once()
