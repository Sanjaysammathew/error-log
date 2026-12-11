from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.enums import TicketPriority, TicketStatus
from app.schemas.userSchema import UserResponse


class TicketBase(BaseModel):
    """Define fields shared by ticket creation and response data.

        Specialized ticket schemas extend this common representation.
    """
    title: str = Field(..., min_length=3, max_length=100)
    description: str | None = Field(default=None, max_length=255)
    priority: TicketPriority = TicketPriority.MEDIUM
    due_date: datetime | None = None

    model_config = ConfigDict(str_strip_whitespace=True)


class TicketCreate(TicketBase):
    """Validate the information supplied when opening a ticket."""

    @field_validator("due_date")
    @classmethod
    def due_date_not_in_past(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        due_date = (
            value.replace(tzinfo=timezone.utc)
            if value.tzinfo is None
            else value
        )
        if due_date < datetime.now(timezone.utc):
            raise ValueError("due_date cannot be in the past")
        return value


class TicketUpdate(BaseModel):
    """Validate editable ticket fields."""

    title: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = None
    priority: TicketPriority | None = None
    due_date: datetime | None = None

    @model_validator(mode="after")
    def reject_null_non_nullable_fields(self) -> "TicketUpdate":
        for field in ("title", "priority"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class TicketUpdateStatus(BaseModel):
    """Validate a requested ticket status."""

    status: TicketStatus


class TicketResponse(TicketBase):
    """Define the ticket information returned by the API.

        The schema presents ticket details in a consistent response shape.
    """
    id: int
    ticket_number: str
    status: TicketStatus
    created_by_id: int
    assigned_admin_id: int
    created_at: datetime
    updated_at: datetime
    image_url: str | None = None
    creator_active: bool = True

    created_by: UserResponse | None = None
    assigned_admin: UserResponse | None = None

    model_config = ConfigDict(from_attributes=True)


class TicketListResponse(BaseModel):
    """Return one page of tickets."""

    items: list[TicketResponse]
    total: int
    page: int
    size: int
