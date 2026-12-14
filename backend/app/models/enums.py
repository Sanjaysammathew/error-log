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


class TicketHistoryAction(str, Enum):
    """Actions recorded in the ticket audit log."""

    TICKET_CREATED = "ticket_created"
    FIELD_UPDATED = "field_updated"
    REMARK_ADDED = "remark_added"
    IMAGE_UPLOADED = "image_uploaded"
    IMAGE_DELETED = "image_deleted"
