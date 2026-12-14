from datetime import datetime
from datetime import timezone
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import UserRole

if TYPE_CHECKING:
    from app.models.error_ticket import ErrorTickets
    from app.models.ticket_remark import TicketRemark
    from app.models.ticket_history import TicketHistory


class user(Base):
    """Represent a user account in the application.

    The model stores account identity, role, and activation information.
    """

    __tablename__ = "users"
    __table_args__ = (
        Index("ix_users_role", "role"),
        Index("ix_users_is_active", "is_active"),
        Index(
            "uq_users_username_ci", text("lower(username)"), unique=True
        ),
        Index("uq_users_email_ci", text("lower(email)"), unique=True),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(
            UserRole,
            name="user_role",
            values_callable=lambda enum_type: [item.value for item in enum_type],
        ),
        default=UserRole.EMPLOYEE,
        server_default=UserRole.EMPLOYEE.value,
        nullable=False,
    )
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default="true", nullable=False
    )

    # Relationships
    ticket_created: Mapped[list["ErrorTickets"]] = relationship(
        "ErrorTickets",
        foreign_keys="ErrorTickets.created_by_id",
        back_populates="created_by",
    )
    tickets_assigned: Mapped[list["ErrorTickets"]] = relationship(
        "ErrorTickets",
        foreign_keys="ErrorTickets.assigned_admin_id",
        back_populates="assigned_admin",
    )
    remarks: Mapped[list["TicketRemark"]] = relationship(
        "TicketRemark", back_populates="user"
    )
    history: Mapped[list["TicketHistory"]] = relationship(
        "TicketHistory", back_populates="changed_by"
    )
