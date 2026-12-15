import pytest
from pydantic import ValidationError

from app.models.enums import UserRole
from app.schemas.error_ticketSchema import (
    EmployeeTicketUpdate,
    ExtendDueDate,
    TicketCreate,
    TicketUpdate,
)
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


def test_user_email_is_limited_to_database_length():
    long_email = "a" * 90 + "@example.com"
    with pytest.raises(ValidationError):
        UserCreate(username="employee", email=long_email, password="password123")
    with pytest.raises(ValidationError):
        UserUpdate(email=long_email)


@pytest.mark.parametrize(
    "username",
    ["1employee", ".employee", "bad-name", "user@name", "a" * 51],
)
def test_usernames_reject_invalid_format(username):
    with pytest.raises(ValidationError):
        UserCreate(
            username=username,
            email="employee@example.com",
            password="password123",
        )


@pytest.mark.parametrize("username", ["1employee", "bad-name"])
def test_user_update_rejects_invalid_username_format(username):
    with pytest.raises(ValidationError):
        UserUpdate(username=username)


def test_username_accepts_allowed_characters_and_case_variants():
    data = UserCreate(
        username="Équipe User_2.0",
        email="employee@example.com",
        password="password123",
    )
    assert data.username == "Équipe User_2.0"


def test_username_accepts_one_character():
    assert (
        UserCreate(
            username="a", email="employee@example.com", password="password1"
        ).username
        == "a"
    )


@pytest.mark.parametrize("password", ["short1", "a" * 16 + "1"])
def test_user_password_length_is_between_eight_and_fifteen_characters(password):
    with pytest.raises(ValidationError):
        UserCreate(username="employee", email="employee@example.com", password=password)
    with pytest.raises(ValidationError):
        UserUpdate(password=password)


@pytest.mark.parametrize("field", ["username", "email", "password"])
def test_user_update_rejects_explicit_null(field):
    with pytest.raises(ValidationError):
        UserUpdate(**{field: None})


@pytest.mark.parametrize("field", ["title", "priority"])
def test_ticket_update_rejects_explicit_null(field):
    with pytest.raises(ValidationError):
        TicketUpdate(**{field: None})


def test_ticket_create_does_not_accept_due_date_input():
    TicketCreate(
        title="Automatic due date",
        description="A valid ticket description",
    )
    assert "due_date" not in TicketCreate.model_fields


def test_ticket_description_length_and_whitespace():
    ticket = TicketCreate(title="  Printer issue  ", description="  " + "x" * 255)
    assert ticket.title == "Printer issue"
    assert ticket.description == "x" * 255

    with pytest.raises(ValidationError):
        TicketCreate(title="Printer issue", description="x" * 256)


@pytest.mark.parametrize("title", ["123", "!?!", "   "])
def test_ticket_title_requires_a_letter(title):
    with pytest.raises(ValidationError):
        TicketCreate(title=title)


def test_ticket_title_trims_and_allows_common_punctuation():
    ticket = TicketCreate(
        title="  Printer #1: can't connect!  ",
        description="A valid ticket description",
    )
    assert ticket.title == "Printer #1: can't connect!"


@pytest.mark.parametrize("model", [TicketCreate, TicketUpdate, EmployeeTicketUpdate])
def test_ticket_title_enforces_three_to_one_hundred_fifty_characters(model):
    values = {"title": "ab"}
    if model is TicketCreate:
        values["description"] = "A valid ticket description"
    with pytest.raises(ValidationError):
        model(**values)

    values["title"] = "a" * 151
    with pytest.raises(ValidationError):
        model(**values)


@pytest.mark.parametrize("model", [TicketCreate, TicketUpdate, EmployeeTicketUpdate])
def test_ticket_description_rejects_symbol_only_content(model):
    with pytest.raises(ValidationError):
        model(**({"title": "Ticket title", "description": "!!!"}))


def test_ticket_text_accepts_sql_words_and_symbols_when_it_has_text():
    ticket = TicketCreate(
        title="SQL incident",
        description="SELECT * FROM logs; --",
    )
    assert ticket.description == "SELECT * FROM logs; --"


def test_admin_ticket_update_enforces_description_limit():
    with pytest.raises(ValidationError):
        TicketUpdate(description="x" * 256)


@pytest.mark.parametrize("extra_days", [0, 31, 1.5, "2", True])
def test_due_date_extension_requires_whole_days_between_one_and_thirty(
    extra_days,
):
    with pytest.raises(ValidationError):
        ExtendDueDate(extra_days=extra_days, reason="More time needed")


@pytest.mark.parametrize("extra_days", [1, 30])
def test_due_date_extension_accepts_range_boundaries(extra_days):
    assert (
        ExtendDueDate(extra_days=extra_days, reason="More time needed").extra_days
        == extra_days
    )


def test_remark_strips_and_enforces_length():
    assert RemarkCreate(remark="  follow-up  ").remark == "follow-up"
    with pytest.raises(ValidationError):
        RemarkCreate(remark="   ")
    with pytest.raises(ValidationError):
        RemarkCreate(remark="x" * 2001)


@pytest.mark.parametrize("remark", ["!!!", "✨✨✨"])
def test_remark_rejects_symbol_only_content(remark):
    with pytest.raises(ValidationError):
        RemarkCreate(remark=remark)


def test_remark_accepts_sql_words_and_symbols_with_alphanumeric_content():
    assert RemarkCreate(remark="DROP TABLE? Not really; SELECT logs.").remark


def test_user_role_is_response_only():
    assert "role" not in UserCreate.model_fields
    assert "role" not in UserUpdate.model_fields
    assert UserResponse.model_fields["role"].annotation is UserRole
