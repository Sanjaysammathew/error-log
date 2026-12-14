from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import TicketPriority, TicketStatus

if TYPE_CHECKING:
    from app.models.ticket_remark import TicketRemark
    from app.models.ticket_history import TicketHistory
    from app.models.user import user


class ErrorTickets(Base):
    """ErrorTicket model class."""

    __tablename__ = "error_tickets"
    __table_args__ = (
        Index("ix_error_tickets_created_by_id", "created_by_id"),
        Index("ix_error_tickets_assigned_admin_id", "assigned_admin_id"),
        Index("ix_error_tickets_status", "status"),
        Index("ix_error_tickets_created_at", "created_at"),
        Index("ix_error_tickets_last_activity_at_id", "last_activity_at", "id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ticket_number: Mapped[str | None] = mapped_column(
        String(20), unique=True, nullable=True
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    status: Mapped[TicketStatus] = mapped_column(
        Enum(
            TicketStatus,
            name="ticket_status",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        nullable=False,
        default=TicketStatus.OPEN,
        server_default=TicketStatus.OPEN.value,
    )
    priority: Mapped[TicketPriority] = mapped_column(
        Enum(
            TicketPriority,
            name="ticket_priority",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        nullable=False,
        default=TicketPriority.MEDIUM,
        server_default=TicketPriority.MEDIUM.value,
    )
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    extended_days: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default="0"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    last_activity_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    last_activity_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    admin_seen_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    employee_seen_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_by_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    assigned_admin_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    image_path: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Relationships
    created_by: Mapped["user"] = relationship(
        "user", foreign_keys=[created_by_id], back_populates="ticket_created"
    )
    assigned_admin: Mapped["user"] = relationship(
        "user", foreign_keys=[assigned_admin_id], back_populates="tickets_assigned"
    )
    last_activity_by: Mapped["user | None"] = relationship(
        "user", foreign_keys=[last_activity_by_id]
    )
    history: Mapped[list["TicketHistory"]] = relationship(
        "TicketHistory", back_populates="ticket", cascade="all, delete-orphan"
    )

    remarks: Mapped[list["TicketRemark"]] = relationship(
        "TicketRemark", back_populates="ticket", cascade="all, delete-orphan"
    )

    @property
    def image_url(self) -> str | None:
        """Return the public URL for the ticket image."""
        if not self.image_path:
            return None
        return f"/uploads/{self.image_path}"

    @property
    def creator_active(self) -> bool:
        """Return whether the ticket creator is active."""
        return self.created_by.is_active if self.created_by is not None else True

    @property
    def has_unread(self) -> bool:
        """Return the viewer-specific unread state prepared by the service."""
        return getattr(self, "_has_unread", False)
