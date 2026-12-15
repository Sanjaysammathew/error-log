from datetime import datetime

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.exc import DataError, IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions.custom_exceptions import (
    InvalidTicketDataError,
    TicketConflictError,
    TicketCreationError,
)
from app.models.enums import TicketHistoryAction, TicketStatus, UserRole
from app.models.error_ticket import ErrorTickets
from app.models.ticket_history import TicketHistory
from app.models.ticket_remark import TicketRemark
from app.models.user import user
from app.repositories.interfaces.ticket_interface import TicketInterface


class TicketRepository(TicketInterface):
    """Provide database access for ticket records.

    The repository implements persistence operations used by services.
    """

    def __init__(self, db: AsyncSession) -> None:
        """Initialize the ticket repository with its database session.

        The session is used for the repository's persistence operations.
        """
        self.db = db

    async def create_ticket(self, new_ticket: ErrorTickets) -> ErrorTickets:
        """Create a support ticket and its initial workflow records.

        The service prepares the ticket before the repository persists it.
        """
        self.db.add(new_ticket)
        try:
            await self.db.flush()
        except IntegrityError as exc:
            await self.db.rollback()
            raise TicketCreationError from exc

        return new_ticket

    async def create_history(self, history: TicketHistory) -> TicketHistory:
        """Add one append-only history row to the transaction."""
        self.db.add(history)
        await self.db.flush()
        return history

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
        filters = [ErrorTickets.created_by_id == created_by_id]
        if overdue:
            filters.extend(
                [
                    ErrorTickets.due_date < func.now(),
                    ErrorTickets.status.notin_(
                        [TicketStatus.RESOLVED, TicketStatus.CLOSED]
                    ),
                ]
            )
        if status is not None:
            filters.append(ErrorTickets.status == status)
        if ticket_number and ticket_number.strip():
            filters.append(
                ErrorTickets.ticket_number.ilike(f"%{ticket_number.strip()}%")
            )
        result = await self.db.execute(
            select(ErrorTickets)
            .options(
                selectinload(ErrorTickets.created_by),
                selectinload(ErrorTickets.assigned_admin),
                selectinload(ErrorTickets.last_activity_by),
            )
            .where(and_(*filters))
            .order_by(ErrorTickets.last_activity_at.desc(), ErrorTickets.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_owned_tickets(
        self,
        created_by_id: int,
        overdue: bool = False,
        status: TicketStatus | None = None,
        ticket_number: str | None = None,
    ) -> int:
        filters = [ErrorTickets.created_by_id == created_by_id]
        if overdue:
            filters.extend(
                [
                    ErrorTickets.due_date < func.now(),
                    ErrorTickets.status.notin_(
                        [TicketStatus.RESOLVED, TicketStatus.CLOSED]
                    ),
                ]
            )
        if status is not None:
            filters.append(ErrorTickets.status == status)
        if ticket_number and ticket_number.strip():
            filters.append(
                ErrorTickets.ticket_number.ilike(f"%{ticket_number.strip()}%")
            )
        result = await self.db.execute(
            select(func.count(ErrorTickets.id)).where(and_(*filters))
        )
        return result.scalar_one()

    async def count_unread_tickets(self, user_id: int, role: UserRole) -> int:
        seen_at = (
            ErrorTickets.admin_seen_at
            if role == UserRole.ADMIN
            else ErrorTickets.employee_seen_at
        )
        filters = [
            ErrorTickets.last_activity_by_id.is_not(None),
            ErrorTickets.last_activity_by_id != user_id,
            or_(seen_at.is_(None), ErrorTickets.last_activity_at > seen_at),
        ]
        if role == UserRole.EMPLOYEE:
            filters.append(ErrorTickets.created_by_id == user_id)
        result = await self.db.execute(
            select(func.count(ErrorTickets.id)).where(and_(*filters))
        )
        return result.scalar_one()

    async def mark_ticket_seen(
        self, ticket_id: int, role: UserRole, seen_at: datetime
    ) -> None:
        seen_field = "admin_seen_at" if role == UserRole.ADMIN else "employee_seen_at"
        try:
            await self.db.execute(
                update(ErrorTickets)
                .where(ErrorTickets.id == ticket_id)
                .values(
                    **{
                        seen_field: seen_at,
                        "updated_at": ErrorTickets.updated_at,
                    }
                )
                .execution_options(synchronize_session=False)
            )
            await self.db.commit()
        except SQLAlchemyError:
            await self.db.rollback()
            raise

    async def get_all_tickets(
        self,
        offset: int,
        limit: int,
        status: TicketStatus | None = None,
        creator_active: bool | None = None,
        overdue: bool = False,
        ticket_number: str | None = None,
    ) -> list[ErrorTickets]:
        query = select(ErrorTickets).options(
            selectinload(ErrorTickets.created_by),
            selectinload(ErrorTickets.assigned_admin),
            selectinload(ErrorTickets.last_activity_by),
        )
        if creator_active is not None:
            query = query.join(ErrorTickets.created_by).where(
                user.is_active.is_(creator_active)
            )
        if status is not None:
            query = query.where(ErrorTickets.status == status)
        if overdue:
            query = query.where(
                ErrorTickets.due_date < func.now(),
                ErrorTickets.status.notin_(
                    [TicketStatus.RESOLVED, TicketStatus.CLOSED]
                ),
            )
        if ticket_number and ticket_number.strip():
            query = query.where(
                ErrorTickets.ticket_number.ilike(f"%{ticket_number.strip()}%")
            )
        result = await self.db.execute(
            query.order_by(ErrorTickets.last_activity_at.desc(), ErrorTickets.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_all_tickets(
        self,
        status: TicketStatus | None = None,
        creator_active: bool | None = None,
        overdue: bool = False,
        ticket_number: str | None = None,
    ) -> int:
        query = select(func.count(ErrorTickets.id))
        if creator_active is not None:
            query = query.join(ErrorTickets.created_by).where(
                user.is_active.is_(creator_active)
            )
        if status is not None:
            query = query.where(ErrorTickets.status == status)
        if overdue:
            query = query.where(
                ErrorTickets.due_date < func.now(),
                ErrorTickets.status.notin_(
                    [TicketStatus.RESOLVED, TicketStatus.CLOSED]
                ),
            )
        if ticket_number and ticket_number.strip():
            query = query.where(
                ErrorTickets.ticket_number.ilike(f"%{ticket_number.strip()}%")
            )
        result = await self.db.execute(query)
        return result.scalar_one()

    async def latest_field_update_employee_flags(
        self, ticket_ids: list[int]
    ) -> dict[int, bool]:
        if not ticket_ids:
            return {}
        latest = (
            select(
                TicketHistory.ticket_id.label("ticket_id"),
                func.max(TicketHistory.id).label("history_id"),
            )
            .where(
                TicketHistory.ticket_id.in_(ticket_ids),
                TicketHistory.action == TicketHistoryAction.FIELD_UPDATED,
            )
            .group_by(TicketHistory.ticket_id)
            .subquery()
        )
        result = await self.db.execute(
            select(TicketHistory.ticket_id, user.role)
            .join(latest, TicketHistory.id == latest.c.history_id)
            .join(user, TicketHistory.changed_by_id == user.id)
        )
        flags = {
            ticket_id: role == UserRole.EMPLOYEE for ticket_id, role in result.all()
        }
        return {ticket_id: flags.get(ticket_id, False) for ticket_id in ticket_ids}

    async def get_ticket_by_id(self, ticket_id: int) -> ErrorTickets | None:
        """Find a support ticket by its identifier.

        The service checks whether the current user may view it.
        """
        result = await self.db.execute(
            select(ErrorTickets)
            .options(
                selectinload(ErrorTickets.created_by),
                selectinload(ErrorTickets.assigned_admin),
                selectinload(ErrorTickets.last_activity_by),
            )
            .where(ErrorTickets.id == ticket_id)
        )
        return result.scalar_one_or_none()

    async def get_ticket_by_id_for_update(self, ticket_id: int) -> ErrorTickets | None:
        result = await self.db.execute(
            select(ErrorTickets)
            .options(
                selectinload(ErrorTickets.created_by),
                selectinload(ErrorTickets.assigned_admin),
                selectinload(ErrorTickets.last_activity_by),
            )
            .where(ErrorTickets.id == ticket_id)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def save_ticket(
        self,
        ticket: ErrorTickets,
        history_rows: list[TicketHistory] | None = None,
    ) -> ErrorTickets:
        self.db.add(ticket)
        if history_rows:
            self.db.add_all(history_rows)
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise TicketConflictError from exc
        except DataError as exc:
            await self.db.rollback()
            raise InvalidTicketDataError from exc
        await self.db.refresh(
            ticket, ["created_by", "assigned_admin", "last_activity_by"]
        )
        return ticket

    async def extend_ticket_due_date(
        self,
        ticket: ErrorTickets,
        history_rows: list[TicketHistory],
        remark: TicketRemark,
    ) -> None:
        self.db.add(ticket)
        self.db.add_all(history_rows)
        self.db.add(remark)
        try:
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise
        await self.db.refresh(
            ticket, ["created_by", "assigned_admin", "last_activity_by"]
        )

    async def commit(self) -> None:
        """Persist the pending database changes.

        The operation finalizes the current transaction.
        """
        try:
            await self.db.commit()
        except IntegrityError as exc:
            await self.db.rollback()
            raise TicketConflictError from exc

    async def rollback(self) -> None:
        await self.db.rollback()

    async def create_remark(self, remark: TicketRemark) -> TicketRemark:
        """Add a remark to the current transaction."""
        self.db.add(remark)
        try:
            await self.db.flush()
        except IntegrityError as exc:
            await self.db.rollback()
            raise TicketConflictError from exc
        await self.db.refresh(remark, ["user", "ticket"])
        return remark

    async def get_remarks(
        self, ticket_id: int, offset: int, limit: int
    ) -> list[TicketRemark]:
        """Return one page of remarks on a ticket."""
        result = await self.db.execute(
            select(TicketRemark)
            .options(
                selectinload(TicketRemark.ticket),
                selectinload(TicketRemark.user),
            )
            .where(TicketRemark.ticket_id == ticket_id)
            .order_by(TicketRemark.created_at.asc(), TicketRemark.id.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_remarks(self, ticket_id: int) -> int:
        result = await self.db.execute(
            select(func.count(TicketRemark.id)).where(
                TicketRemark.ticket_id == ticket_id
            )
        )
        return result.scalar_one()

    async def get_history(
        self,
        ticket_id: int | None,
        offset: int,
        limit: int,
    ) -> list[TicketHistory]:
        """Retrieve one ordered page of ticket history."""
        query = select(TicketHistory).options(selectinload(TicketHistory.changed_by))
        if ticket_id is not None:
            query = query.where(TicketHistory.ticket_id == ticket_id)
        result = await self.db.execute(
            query.order_by(TicketHistory.created_at.desc(), TicketHistory.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_history(self, ticket_id: int | None) -> int:
        query = select(func.count(TicketHistory.id))
        if ticket_id is not None:
            query = query.where(TicketHistory.ticket_id == ticket_id)
        result = await self.db.execute(query)
        return result.scalar_one()
