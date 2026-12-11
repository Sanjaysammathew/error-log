from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import TicketHistoryAction


class TicketHistoryResponse(BaseModel):
    """Define one append-only ticket history entry."""

    id: int
    ticket_id: int
    action: TicketHistoryAction
    field_name: str | None = None
    previous_value: str | None = None
    new_value: str | None = None
    changed_by_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketHistoryListResponse(BaseModel):
    """Return one page of ticket history."""

    items: list[TicketHistoryResponse]
    total: int
    page: int
    size: int
