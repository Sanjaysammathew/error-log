from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.exc import DataError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.custom_exceptions import InvalidTicketDataError
from app.models.error_ticket import ErrorTickets
from app.repositories.implementations.ticket_repository import TicketRepository
from app.repositories.implementations.user_repository import UserRepository


@pytest.mark.asyncio
async def test_user_lookup_returns_first_when_username_and_email_match_different_rows():
    db = AsyncMock(spec=AsyncSession)
    result = MagicMock()
    expected_user = object()
    result.scalars.return_value.first.return_value = expected_user
    db.execute.return_value = result

    found = await UserRepository(db).get_by_username_or_email(
        "matches-username", "matches-email"
    )

    assert found is expected_user
    result.scalars.return_value.first.assert_called_once_with()


@pytest.mark.asyncio
async def test_ticket_data_error_rolls_back_and_maps_to_400_error():
    db = AsyncMock(spec=AsyncSession)
    db.commit.side_effect = DataError("UPDATE", {}, Exception("bad value"))
    ticket = ErrorTickets(
        id=1,
        title="Ticket",
        created_by_id=1,
        assigned_admin_id=1,
    )

    with pytest.raises(InvalidTicketDataError):
        await TicketRepository(db).save_ticket(ticket)

    db.rollback.assert_awaited_once()
