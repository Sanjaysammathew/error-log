from app.exceptions.custom_exceptions import TicketConflictError
from app.models.enums import TicketStatus

EDITABLE_BY_EMPLOYEE = {TicketStatus.OPEN}
EDITABLE_BY_ADMIN = {TicketStatus.OPEN, TicketStatus.IN_PROGRESS}
IMAGE_UPLOAD_ALLOWED = {TicketStatus.OPEN, TicketStatus.IN_PROGRESS}
DUE_DATE_EXTENDABLE = {TicketStatus.OPEN, TicketStatus.IN_PROGRESS}
REMARK_ALLOWED = {
    TicketStatus.OPEN,
    TicketStatus.IN_PROGRESS,
    TicketStatus.RESOLVED,
}

STATUS_TRANSITIONS = {
    TicketStatus.OPEN: {TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED},
    TicketStatus.IN_PROGRESS: {TicketStatus.OPEN, TicketStatus.RESOLVED},
    TicketStatus.RESOLVED: {TicketStatus.CLOSED, TicketStatus.IN_PROGRESS},
    TicketStatus.CLOSED: set(),
}


def ensure_status(ticket, allowed: set[TicketStatus], action: str) -> None:
    if ticket.status not in allowed:
        raise TicketConflictError(
            f"Cannot {action} when ticket is {ticket.status.value}"
        )


def ensure_transition(current: TicketStatus, new: TicketStatus) -> None:
    if new not in STATUS_TRANSITIONS[current]:
        raise TicketConflictError(
            f"Cannot change status from {current.value} to {new.value}"
        )
