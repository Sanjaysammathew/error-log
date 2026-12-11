from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.exceptions.custom_exceptions import TicketNotFoundError
from app.models.enums import TicketHistoryAction
from app.models.ticket_history import TicketHistory
from app.models.user import user
from app.models.enums import UserRole
from app.repositories.interfaces.ticket_interface import TicketInterface
from app.services.history_service import HistoryService
from app.services.ticket_service import build_history_rows


@pytest.fixture
def ticket_repository():
    return AsyncMock(spec=TicketInterface)


@pytest.fixture
def history_service(ticket_repository):
    return HistoryService(ticket_repository)


def test_field_history_helper_creates_one_row_per_changed_field():
    rows = build_history_rows(
        ticket_id=10,
        changed_by_id=1,
        old_values={"title": "Old", "priority": "low"},
        new_values={"title": "New", "priority": "low"},
    )

    assert len(rows) == 1
    assert rows[0].field_name == "title"
    assert rows[0].previous_value == "Old"
    assert rows[0].new_value == "New"


def test_image_upload_history_row_is_created():
    rows = build_history_rows(
        ticket_id=10,
        changed_by_id=1,
        action=TicketHistoryAction.IMAGE_UPLOADED,
        new_values={"image_path": "random.png"},
    )

    assert len(rows) == 1
    assert rows[0].action == TicketHistoryAction.IMAGE_UPLOADED
    assert rows[0].field_name == "image_path"
    assert rows[0].new_value == "random.png"


@pytest.mark.asyncio
async def test_get_history_returns_paginated_items(history_service, ticket_repository):
    history = [
        TicketHistory(
            id=1,
            ticket_id=10,
            action=TicketHistoryAction.FIELD_UPDATED,
            field_name="status",
            previous_value="open",
            new_value="in_progress",
            changed_by_id=1,
            changed_by=user(id=1, username="admin", role=UserRole.ADMIN),
            created_at=datetime.now(timezone.utc),
        )
    ]
    ticket_repository.get_ticket_by_id.return_value = SimpleNamespace(id=10)
    ticket_repository.get_history.return_value = history
    ticket_repository.count_history.return_value = 1

    result = await history_service.get_history(page=2, size=5, ticket_id=10)

    assert result.items[0].new_value == "in_progress"
    assert result.items[0].changed_by_id == 1
    assert (result.total, result.page, result.size) == (1, 2, 5)
    ticket_repository.get_history.assert_awaited_once_with(10, 5, 5)


@pytest.mark.asyncio
async def test_get_missing_ticket_history_raises_not_found(
    history_service, ticket_repository
):
    ticket_repository.get_ticket_by_id.return_value = None

    with pytest.raises(TicketNotFoundError):
        await history_service.get_history(page=1, size=10, ticket_id=999)

    ticket_repository.get_history.assert_not_awaited()
