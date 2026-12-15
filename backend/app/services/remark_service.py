from datetime import datetime, timezone

from app.exceptions.custom_exceptions import TicketNotFoundError
from app.models.enums import TicketHistoryAction
from app.models.error_ticket import ErrorTickets
from app.models.ticket_history import TicketHistory
from app.models.ticket_remark import TicketRemark
from app.models.user import user
from app.repositories.interfaces.ticket_interface import TicketInterface
from app.schemas.ticket_remarkSchema import RemarkCreate, RemarkListResponse
from app.services.ticket_rules import REMARK_ALLOWED, ensure_status


class RemarkService:
    """Apply ticket ownership rules to remarks."""

    def __init__(self, ticket_repository: TicketInterface) -> None:
        self.ticket_repository = ticket_repository

    async def add_remark(
        self,
        ticket_id: int,
        data: RemarkCreate,
        current_user: user,
        owner_id: int | None,
    ) -> TicketRemark:
        """Add a remark when the ticket exists and is in scope."""
        ticket = await self._get_ticket(ticket_id, owner_id)
        ensure_status(ticket, REMARK_ALLOWED, "add remark")
        remark = TicketRemark(
            ticket_id=ticket.id,
            user_id=current_user.id,
            remark=data.remark.strip(),
            ticket=ticket,
            user=current_user,
        )
        activity_at = datetime.now(timezone.utc)
        remark.created_at = activity_at
        ticket.last_activity_at = activity_at
        ticket.last_activity_by_id = current_user.id
        ticket.last_activity_type = "remark_added"
        ticket.last_activity_by = current_user
        ticket._has_unread = False
        await self.ticket_repository.create_remark(remark)
        await self.ticket_repository.create_history(
            TicketHistory(
                ticket_id=ticket.id,
                action=TicketHistoryAction.REMARK_ADDED,
                new_value=data.remark.strip(),
                changed_by_id=current_user.id,
            )
        )
        await self.ticket_repository.commit()
        return remark

    async def get_remarks(
        self, ticket_id: int, owner_id: int | None, page: int, size: int
    ) -> RemarkListResponse:
        """Return one page of remarks when the ticket is in scope."""
        await self._get_ticket(ticket_id, owner_id)
        offset = (page - 1) * size
        items = await self.ticket_repository.get_remarks(ticket_id, offset, size)
        total = await self.ticket_repository.count_remarks(ticket_id)
        return RemarkListResponse(items=items, total=total, page=page, size=size)

    async def _get_ticket(
        self, ticket_id: int, owner_id: int | None
    ) -> ErrorTickets:
        ticket = await self.ticket_repository.get_ticket_by_id(ticket_id)
        if ticket is None or (
            owner_id is not None and ticket.created_by_id != owner_id
        ):
            raise TicketNotFoundError
        return ticket
