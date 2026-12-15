from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest

from app.exceptions.custom_exceptions import TicketNotFoundError
from app.models.enums import TicketStatus, UserRole
from app.models.error_ticket import ErrorTickets
from app.models.ticket_remark import TicketRemark
from app.models.user import user
from app.repositories.interfaces.ticket_interface import TicketInterface
from app.schemas.ticket_remarkSchema import RemarkCreate
from app.services.remark_service import RemarkService


@pytest.fixture
def ticket_repository():
    return AsyncMock(spec=TicketInterface)


@pytest.fixture
def remark_service(ticket_repository):
    return RemarkService(ticket_repository)


def make_ticket():
    return ErrorTickets(
        id=10,
        title="Printer issue",
        created_by_id=3,
        assigned_admin_id=1,
        status=TicketStatus.OPEN,
    )


@pytest.mark.asyncio
async def test_admin_adds_remark(remark_service, ticket_repository):
    admin = user(id=1, role=UserRole.ADMIN, is_active=True)
    ticket_repository.get_ticket_by_id.return_value = make_ticket()
    ticket_repository.create_remark.side_effect = lambda value: value

    result = await remark_service.add_remark(
        10, RemarkCreate(remark="Investigating"), admin, None
    )

    assert result.ticket_id == 10
    assert result.user_id == 1
    ticket = ticket_repository.get_ticket_by_id.return_value
    assert ticket.last_activity_type == "remark_added"
    assert ticket.last_activity_by_id == admin.id
    ticket_repository.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_employee_adds_remark_to_own_ticket(remark_service, ticket_repository):
    employee = user(id=3, role=UserRole.EMPLOYEE, is_active=True)
    ticket_repository.get_ticket_by_id.return_value = make_ticket()
    ticket_repository.create_remark.side_effect = lambda value: value

    result = await remark_service.add_remark(
        10, RemarkCreate(remark="Please check"), employee, 3
    )

    assert result.user_id == 3
    ticket_repository.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_employee_cannot_add_remark_to_another_ticket(
    remark_service, ticket_repository
):
    employee = user(id=3, role=UserRole.EMPLOYEE, is_active=True)
    ticket_repository.get_ticket_by_id.return_value = ErrorTickets(
        id=10,
        title="Printer issue",
        created_by_id=5,
        assigned_admin_id=1,
    )

    with pytest.raises(TicketNotFoundError):
        await remark_service.add_remark(
            10, RemarkCreate(remark="Please check"), employee, 3
        )

    ticket_repository.create_remark.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_remarks_returns_paginated_items(remark_service, ticket_repository):
    ticket_repository.get_ticket_by_id.return_value = make_ticket()
    remark = TicketRemark(
        id=1,
        ticket_id=10,
        user_id=3,
        remark="Investigating",
        created_at=datetime.now(timezone.utc),
        user=user(id=3, username="employee", role=UserRole.EMPLOYEE),
    )
    ticket_repository.get_remarks.return_value = [remark]
    ticket_repository.count_remarks.return_value = 1

    result = await remark_service.get_remarks(10, None, page=2, size=5)

    assert result.items[0].remark == "Investigating"
    assert (result.total, result.page, result.size) == (1, 2, 5)
    ticket_repository.get_remarks.assert_awaited_once_with(10, 5, 5)
