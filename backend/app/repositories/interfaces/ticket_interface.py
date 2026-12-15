from abc import ABC, abstractmethod
from datetime import datetime

from app.models.enums import TicketStatus, UserRole
from app.models.error_ticket import ErrorTickets
from app.models.ticket_history import TicketHistory
from app.models.ticket_remark import TicketRemark


class TicketInterface(ABC):
    """Specify the repository operations for ticket data.

    Concrete repositories implement this contract for application services.
    """

    @abstractmethod
    async def create_ticket(self, new_ticket: ErrorTickets) -> ErrorTickets:
        """Create a support ticket and its initial workflow records.

        The service prepares the ticket before the repository persists it.
        """
        raise NotImplementedError

    @abstractmethod
    async def create_history(self, history: TicketHistory) -> TicketHistory:
        """Add one append-only history row to the transaction."""
        raise NotImplementedError

    @abstractmethod
    async def commit(self) -> None:
        """Persist the pending database changes.

        The operation finalizes the current transaction.
        """
        raise NotImplementedError

    @abstractmethod
    async def rollback(self) -> None:
        """Rollback the current transaction."""
        raise NotImplementedError

    @abstractmethod
    async def get_ticket_by_id(self, ticket_id: int) -> ErrorTickets | None:
        """Find a support ticket by its identifier.

        The service checks whether the current user may view it.
        """
        raise NotImplementedError

    @abstractmethod
    async def get_ticket_by_id_for_update(self, ticket_id: int) -> ErrorTickets | None:
        """Find and lock a ticket before applying a cumulative update."""
        raise NotImplementedError

    @abstractmethod
    async def get_owned_tickets(
        self,
        created_by_id: int,
        offset: int,
        limit: int,
        overdue: bool = False,
        status: TicketStatus | None = None,
        ticket_number: str | None = None,
    ) -> list[ErrorTickets]:
        """Return one page of tickets created by a user."""
        raise NotImplementedError

    @abstractmethod
    async def count_owned_tickets(
        self,
        created_by_id: int,
        overdue: bool = False,
        status: TicketStatus | None = None,
        ticket_number: str | None = None,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    async def count_unread_tickets(self, user_id: int, role: UserRole) -> int:
        """Count unread tickets visible to the given user role."""
        raise NotImplementedError

    @abstractmethod
    async def mark_ticket_seen(
        self, ticket_id: int, role: UserRole, seen_at: datetime
    ) -> None:
        """Update only the role-specific seen timestamp."""
        raise NotImplementedError

    @abstractmethod
    async def get_all_tickets(
        self,
        offset: int,
        limit: int,
        status: TicketStatus | None = None,
        creator_active: bool | None = None,
        overdue: bool = False,
        ticket_number: str | None = None,
    ) -> list[ErrorTickets]:
        raise NotImplementedError

    @abstractmethod
    async def count_all_tickets(
        self,
        status: TicketStatus | None = None,
        creator_active: bool | None = None,
        overdue: bool = False,
        ticket_number: str | None = None,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    async def latest_field_update_employee_flags(
        self, ticket_ids: list[int]
    ) -> dict[int, bool]:
        raise NotImplementedError

    @abstractmethod
    async def save_ticket(
        self,
        ticket: ErrorTickets,
        history_rows: list[TicketHistory] | None = None,
    ) -> ErrorTickets:
        raise NotImplementedError

    @abstractmethod
    async def extend_ticket_due_date(
        self,
        ticket: ErrorTickets,
        history_rows: list[TicketHistory],
        remark: TicketRemark,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    async def create_remark(self, remark: TicketRemark) -> TicketRemark:
        raise NotImplementedError

    @abstractmethod
    async def get_remarks(
        self, ticket_id: int, offset: int, limit: int
    ) -> list[TicketRemark]:
        raise NotImplementedError

    @abstractmethod
    async def count_remarks(self, ticket_id: int) -> int:
        raise NotImplementedError

    @abstractmethod
    async def get_history(
        self,
        ticket_id: int | None,
        offset: int,
        limit: int,
    ) -> list[TicketHistory]:
        raise NotImplementedError

    @abstractmethod
    async def count_history(self, ticket_id: int | None) -> int:
        raise NotImplementedError
