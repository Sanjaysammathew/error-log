from enum import Enum


class UserRole(str, Enum):
    """Roles supported by the API."""

    ADMIN = "admin"
    EMPLOYEE = "employee"


class TicketPriority(str, Enum):
    """Priority levels supported by tickets."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TicketStatus(str, Enum):
    """States supported by the ticket workflow."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


ALLOWED_STATUS_TRANSITIONS: dict[TicketStatus, frozenset[TicketStatus]] = {
    TicketStatus.OPEN: frozenset({TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED}),
    TicketStatus.IN_PROGRESS: frozenset({TicketStatus.OPEN, TicketStatus.RESOLVED}),
    TicketStatus.RESOLVED: frozenset(
        {TicketStatus.CLOSED, TicketStatus.IN_PROGRESS}
    ),
    TicketStatus.CLOSED: frozenset(),
}


class TicketHistoryAction(str, Enum):
    """Actions recorded in the ticket audit log."""

    TICKET_CREATED = "ticket_created"
    FIELD_UPDATED = "field_updated"
    REMARK_ADDED = "remark_added"
    IMAGE_UPLOADED = "image_uploaded"
