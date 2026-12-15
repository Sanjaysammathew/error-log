from datetime import datetime, timezone

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    field_validator,
    model_validator,
)

from app.models.enums import TicketPriority, TicketStatus, UserRole
from app.schemas.userSchema import UserResponse
from app.schemas.validators import validate_description, validate_title


class TicketActivityUser(BaseModel):
    """Public identity fields for the author of the latest ticket activity."""

    id: int
    username: str
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


class TicketBase(BaseModel):
    """Define fields shared by ticket creation and response data.

        Specialized ticket schemas extend this common representation.
    """
    title: str = Field(..., min_length=3, max_length=100)
    priority: TicketPriority = TicketPriority.MEDIUM

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("title")
    @classmethod
    def title_must_contain_a_letter(cls, value: str) -> str:
        return validate_title(value)

class TicketCreate(TicketBase):
    """Validate the information supplied when opening a ticket."""
    description: str = Field(..., min_length=10, max_length=255)

    @field_validator("description")
    @classmethod
    def valid_description(cls, value: str) -> str:
        return validate_description(value)

class TicketUpdate(BaseModel):
    """Validate editable ticket fields."""

    title: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, min_length=10, max_length=255)
    priority: TicketPriority | None = None

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("title")
    @classmethod
    def title_must_contain_a_letter(cls, value: str | None) -> str | None:
        return validate_title(value)

    @field_validator("description")
    @classmethod
    def description_must_contain_a_letter_or_number(
        cls, value: str | None
    ) -> str | None:
        return validate_description(value)

    @model_validator(mode="after")
    def reject_null_non_nullable_fields(self) -> "TicketUpdate":
        for field in ("title", "priority"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class EmployeeTicketUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    title: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, min_length=10, max_length=255)

    @field_validator("title")
    @classmethod
    def title_must_contain_a_letter(cls, value: str | None) -> str | None:
        return validate_title(value)

    @field_validator("description")
    @classmethod
    def description_must_contain_a_letter_or_number(
        cls, value: str | None
    ) -> str | None:
        return validate_description(value)

    @model_validator(mode="after")
    def reject_null_title(self) -> "EmployeeTicketUpdate":
        if "title" in self.model_fields_set and self.title is None:
            raise ValueError("title cannot be null")
        return self


class TicketUpdateStatus(BaseModel):
    """Validate a requested ticket status."""

    status: TicketStatus


class ExtendDueDate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    extra_days: int = Field(..., strict=True, ge=1, le=30)
    reason: str = Field(..., min_length=5, max_length=2000)

    @field_validator("reason")
    @classmethod
    def reason_has_letters(cls, value: str) -> str:
        if sum(c.isalpha() for c in value) < 3:
            raise ValueError("Reason must contain at least 3 letters.")
        return value


class TicketResponse(BaseModel):
    """Define the ticket information returned by the API.

        The schema presents ticket details in a consistent response shape.
    """
    id: int
    ticket_number: str
    title: str
    description: str | None = None
    priority: TicketPriority
    status: TicketStatus
    created_by_id: int
    assigned_admin_id: int
    created_at: datetime
    updated_at: datetime
    image_url: str | None = None
    creator_active: bool = True
    due_date: datetime | None = None
    extended_days: int = 0
    last_edited_by_employee: bool = False
    last_activity_at: datetime
    last_activity_by_id: int | None = None
    last_activity_type: str | None = None
    last_activity_by: TicketActivityUser | None = None
    has_unread: bool = False

    created_by: UserResponse | None = None
    assigned_admin: UserResponse | None = None

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def is_overdue(self) -> bool:
        return (
            self.due_date is not None
            and self.status not in {TicketStatus.RESOLVED, TicketStatus.CLOSED}
            and self.due_date.replace(tzinfo=timezone.utc)
            < datetime.now(timezone.utc)
        )


class TicketListResponse(BaseModel):
    """Return one page of tickets."""

    items: list[TicketResponse]
    total: int
    page: int
    size: int


class TicketUnreadCountResponse(BaseModel):
    """Return the unread ticket count for the authenticated user."""

    count: int
