from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.models.enums import UserRole
from app.schemas.error_ticketSchema import TicketCreate, TicketUpdate
from app.schemas.ticket_remarkSchema import RemarkCreate
from app.schemas.userSchema import UserCreate, UserResponse, UserUpdate


def test_user_create_strips_fields_and_lowercases_email():
    data = UserCreate(
        username="  employee  ",
        email="  EMPLOYEE@EXAMPLE.COM ",
        password="password123",
    )

    assert data.username == "employee"
    assert str(data.email) == "employee@example.com"
    assert "role" not in data.model_dump()


@pytest.mark.parametrize("field", ["username", "email", "password"])
def test_user_update_rejects_explicit_null(field):
    with pytest.raises(ValidationError):
        UserUpdate(**{field: None})


@pytest.mark.parametrize("field", ["title", "priority"])
def test_ticket_update_rejects_explicit_null(field):
    with pytest.raises(ValidationError):
        TicketUpdate(**{field: None})


def test_ticket_create_rejects_past_due_date_and_accepts_naive_future():
    with pytest.raises(ValidationError):
        TicketCreate(
            title="Past due",
            due_date=datetime.now(timezone.utc) - timedelta(days=1),
        )

    ticket = TicketCreate(
        title="Future due",
        due_date=datetime.now(timezone.utc).replace(tzinfo=None)
        + timedelta(days=1),
    )
    assert ticket.due_date is not None


def test_ticket_description_length_and_whitespace():
    ticket = TicketCreate(title="  Printer issue  ", description="  " + "x" * 255)
    assert ticket.title == "Printer issue"
    assert ticket.description == "x" * 255

    with pytest.raises(ValidationError):
        TicketCreate(title="Printer issue", description="x" * 256)


def test_remark_strips_and_enforces_length():
    assert RemarkCreate(remark="  follow-up  ").remark == "follow-up"
    with pytest.raises(ValidationError):
        RemarkCreate(remark="   ")
    with pytest.raises(ValidationError):
        RemarkCreate(remark="x" * 2001)


def test_user_role_is_response_only():
    assert "role" not in UserCreate.model_fields
    assert "role" not in UserUpdate.model_fields
    assert UserResponse.model_fields["role"].annotation is UserRole
