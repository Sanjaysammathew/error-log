from app.exceptions.custom_exceptions import TicketNotFoundError
from app.models.ticket_history import TicketHistory
from app.repositories.interfaces.ticket_interface import TicketInterface
from app.schemas.ticket_historySchema import TicketHistoryListResponse


class HistoryService:
    """Provide paginated status history for existing tickets."""

    def __init__(self, ticket_repository: TicketInterface) -> None:
        self.ticket_repository = ticket_repository

    async def get_history(
        self,
        page: int,
        size: int,
        ticket_id: int | None = None,
    ) -> TicketHistoryListResponse:
        """Return one page of append-only ticket history."""
        if (
            ticket_id is not None
            and await self.ticket_repository.get_ticket_by_id(ticket_id) is None
        ):
            raise TicketNotFoundError

        offset = (page - 1) * size
        items: list[TicketHistory] = await self.ticket_repository.get_history(
            ticket_id, offset, size
        )
        total = await self.ticket_repository.count_history(ticket_id)
        return TicketHistoryListResponse(items=items, total=total, page=page, size=size)
