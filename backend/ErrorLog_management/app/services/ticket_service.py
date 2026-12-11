import logging
from datetime import datetime, timezone

from sqlalchemy.exc import SQLAlchemyError

from app.exceptions.custom_exceptions import (
    AppError,
    InvalidTicketStatusTransitionError,
    TicketConflictError,
    TicketCreationError,
    TicketNotFoundError,
)
from app.models.error_ticket import ErrorTickets
from app.models.enums import (
    ALLOWED_STATUS_TRANSITIONS,
    TicketStatus,
    TicketHistoryAction,
    UserRole,
)
from app.models.ticket_history import TicketHistory
from app.models.user import user
from app.repositories.interfaces.ticket_interface import TicketInterface
from app.repositories.interfaces.user_interface import UserInterface
from app.scripts.ticket_number import generate_ticket_number
from app.schemas.error_ticketSchema import (
    TicketCreate,
    TicketListResponse,
    TicketUpdate,
)
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)


def build_history_rows(
    ticket_id: int,
    changed_by_id: int,
    old_values: dict[str, object] | None = None,
    new_values: dict[str, object] | None = None,
    action: TicketHistoryAction = TicketHistoryAction.FIELD_UPDATED,
) -> list[TicketHistory]:
    """Compare old and new values and create one row per changed field."""
    if action == TicketHistoryAction.TICKET_CREATED:
        return [
            TicketHistory(
                ticket_id=ticket_id,
                action=action,
                changed_by_id=changed_by_id,
            )
        ]

    old_values = old_values or {}
    new_values = new_values or {}
    now = datetime.now(timezone.utc)
    rows: list[TicketHistory] = []
    for field_name, new_value in new_values.items():
        previous_value = old_values.get(field_name)
        if previous_value == new_value:
            continue
        rows.append(
            TicketHistory(
                ticket_id=ticket_id,
                action=action,
                field_name=field_name,
                previous_value=_history_value(previous_value),
                new_value=_history_value(new_value),
                changed_by_id=changed_by_id,
                created_at=now,
            )
        )
    return rows


def _history_value(value: object | None) -> str | None:
    if value is None:
        return None
    if hasattr(value, "value"):
        return str(getattr(value, "value"))
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


class TicketService:
    """Apply ticket rules and coordinate repository operations."""

    def __init__(
        self,
        ticket_repository: TicketInterface,
        user_repository: UserInterface,
        email_service: EmailService,
    ) -> None:
        self.ticket_repository = ticket_repository
        self.user_repository = user_repository
        self.email_service = email_service

    async def create_ticket(
        self, ticket_data: TicketCreate, current_user: user
    ) -> ErrorTickets:
        """Create an open ticket and assign the first active administrator."""
        assigned_admin = await self.user_repository.get_by_role(UserRole.ADMIN)
        if assigned_admin is None:
            raise TicketCreationError("No active administrator is available")

        now = datetime.now(timezone.utc)
        due_date = self._normalize_datetime(ticket_data.due_date)
        ticket = ErrorTickets(
            title=ticket_data.title,
            description=ticket_data.description,
            priority=ticket_data.priority,
            due_date=due_date,
            created_by_id=current_user.id,
            assigned_admin_id=assigned_admin.id,
            status=TicketStatus.OPEN,
            created_at=now,
            updated_at=now,
            created_by=current_user,
            assigned_admin=assigned_admin,
        )

        try:
            await self.ticket_repository.create_ticket(ticket)
            ticket.ticket_number = generate_ticket_number(ticket.id, now)
            await self.ticket_repository.create_history(
                build_history_rows(
                    ticket.id,
                    current_user.id,
                    action=TicketHistoryAction.TICKET_CREATED,
                )[0]
            )
            await self.ticket_repository.commit()
        except AppError:
            await self.ticket_repository.rollback()
            raise
        except SQLAlchemyError as exc:
            await self.ticket_repository.rollback()
            raise TicketCreationError from exc

        try:
            await self.email_service.send_ticket_created(ticket)
        except Exception:
            logger.exception(
                "Ticket %s was created, but its notification email failed",
                ticket.ticket_number,
            )
        try:
            await self.email_service.send_ticket_created_admin(
                ticket, assigned_admin
            )
        except Exception:
            logger.exception(
                "Ticket %s was created, but the admin notification email failed",
                ticket.ticket_number,
            )
        return ticket

    async def get_my_tickets(
        self, created_by_id: int, page: int, size: int
    ) -> TicketListResponse:
        """Return one page of tickets created by the given employee."""
        offset = (page - 1) * size
        items = await self.ticket_repository.get_owned_tickets(
            created_by_id, offset, size
        )
        total = await self.ticket_repository.count_owned_tickets(created_by_id)
        return TicketListResponse(
            items=items, total=total, page=page, size=size
        )

    async def get_all_tickets(
        self,
        page: int,
        size: int,
        status: TicketStatus | None = None,
        creator_active: bool | None = None,
    ) -> TicketListResponse:
        """Return one page of tickets, optionally filtered by status."""
        offset = (page - 1) * size
        items = await self.ticket_repository.get_all_tickets(
            offset, size, status, creator_active
        )
        total = await self.ticket_repository.count_all_tickets(
            status, creator_active
        )
        return TicketListResponse(
            items=items, total=total, page=page, size=size
        )

    async def get_ticket_by_id(
        self, ticket_id: int, owner_id: int | None = None
    ) -> ErrorTickets:
        """Return a ticket, hiding tickets outside an employee's ownership."""
        ticket = await self.ticket_repository.get_ticket_by_id(ticket_id)
        if ticket is None or (
            owner_id is not None and ticket.created_by_id != owner_id
        ):
            raise TicketNotFoundError
        return ticket

    async def update_ticket(
        self,
        ticket_id: int,
        ticket_data: TicketUpdate,
        changed_by: user,
    ) -> ErrorTickets:
        """Update ticket fields permitted to administrators."""
        ticket = await self.get_ticket_by_id(ticket_id)
        if ticket.status == TicketStatus.CLOSED:
            raise TicketConflictError("Closed tickets cannot be modified")
        changes = ticket_data.model_dump(exclude_unset=True)
        if not changes:
            return ticket
        if "due_date" in changes:
            changes["due_date"] = self._normalize_datetime(changes["due_date"])
        old_values = {field: getattr(ticket, field) for field in changes}
        for field, value in changes.items():
            setattr(ticket, field, value)
        ticket.updated_at = datetime.now(timezone.utc)
        history_rows = build_history_rows(
            ticket.id,
            changed_by.id,
            old_values,
            changes,
        )
        return await self.ticket_repository.save_ticket(ticket, history_rows)

    async def update_ticket_status(
        self, ticket_id: int, new_status: TicketStatus, changed_by: user
    ) -> ErrorTickets:
        """Apply one allowed status transition and record it."""
        ticket = await self.get_ticket_by_id(ticket_id)
        old_status = ticket.status
        if new_status not in ALLOWED_STATUS_TRANSITIONS[old_status]:
            raise InvalidTicketStatusTransitionError(
                f"Cannot change a ticket from {old_status.value} to "
                f"{new_status.value}"
            )

        now = datetime.now(timezone.utc)
        ticket.status = new_status
        ticket.updated_at = now
        history_rows = build_history_rows(
            ticket.id,
            changed_by.id,
            {"status": old_status},
            {"status": new_status},
        )
        updated_ticket = await self.ticket_repository.save_ticket(
            ticket, history_rows
        )

        if (
            new_status == TicketStatus.CLOSED
            and updated_ticket.created_by is not None
            and updated_ticket.created_by.is_active
        ):
            try:
                await self.email_service.send_ticket_closed(updated_ticket)
            except Exception:
                logger.exception(
                    "Ticket %s was closed, but its notification email failed",
                    updated_ticket.ticket_number,
                )
        return updated_ticket

    @staticmethod
    def _normalize_datetime(value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
