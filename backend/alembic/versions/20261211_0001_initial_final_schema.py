"""Create the final ErrorLog Management schema.

Revision ID: 20261211_initial
Revises:
"""

from alembic import op
import sqlalchemy as sa


revision = "20261211_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("email", sa.String(length=100), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column(
            "role",
            sa.Enum("admin", "employee", name="user_role"),
            server_default="employee",
            nullable=False,
        ),
        sa.Column("department", sa.String(length=100), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        sa.UniqueConstraint("username"),
    )
    op.create_index("ix_users_role", "users", ["role"])
    op.create_index("ix_users_is_active", "users", ["is_active"])

    op.create_table(
        "error_tickets",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("ticket_number", sa.String(length=20), nullable=True),
        sa.Column("title", sa.String(length=100), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "open",
                "in_progress",
                "resolved",
                "closed",
                name="ticket_status",
            ),
            server_default="open",
            nullable=False,
        ),
        sa.Column(
            "priority",
            sa.Enum("low", "medium", "high", name="ticket_priority"),
            server_default="medium",
            nullable=False,
        ),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("created_by_id", sa.Integer(), nullable=False),
        sa.Column("assigned_admin_id", sa.Integer(), nullable=False),
        sa.Column("image_path", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(["assigned_admin_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["created_by_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ticket_number"),
    )
    op.create_index(
        "ix_error_tickets_assigned_admin_id",
        "error_tickets",
        ["assigned_admin_id"],
    )
    op.create_index(
        "ix_error_tickets_created_by_id",
        "error_tickets",
        ["created_by_id"],
    )
    op.create_index("ix_error_tickets_status", "error_tickets", ["status"])
    op.create_index(
        "ix_error_tickets_created_at",
        "error_tickets",
        ["created_at"],
    )

    op.create_table(
        "ticket_remarks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ticket_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("remark", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["ticket_id"], ["error_tickets.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_ticket_remarks_ticket_id",
        "ticket_remarks",
        ["ticket_id"],
    )
    op.create_index(
        "ix_ticket_remarks_user_id",
        "ticket_remarks",
        ["user_id"],
    )
    op.create_index(
        "ix_ticket_remarks_created_at",
        "ticket_remarks",
        ["created_at"],
    )

    op.create_table(
        "ticket_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ticket_id", sa.Integer(), nullable=False),
        sa.Column(
            "action",
            sa.Enum(
                "ticket_created",
                "field_updated",
                "remark_added",
                "image_uploaded",
                name="ticket_history_action",
            ),
            nullable=False,
        ),
        sa.Column("field_name", sa.String(length=50), nullable=True),
        sa.Column("previous_value", sa.Text(), nullable=True),
        sa.Column("new_value", sa.Text(), nullable=True),
        sa.Column("changed_by_id", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["changed_by_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["ticket_id"], ["error_tickets.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_ticket_history_ticket_id",
        "ticket_history",
        ["ticket_id"],
    )
    op.create_index(
        "ix_ticket_history_changed_by_id",
        "ticket_history",
        ["changed_by_id"],
    )
    op.create_index(
        "ix_ticket_history_created_at",
        "ticket_history",
        ["created_at"],
    )


def downgrade() -> None:
    op.drop_table("ticket_history")
    op.drop_table("ticket_remarks")
    op.drop_table("error_tickets")
    op.drop_table("users")
    op.execute("DROP TYPE IF EXISTS ticket_history_action")
    op.execute("DROP TYPE IF EXISTS ticket_status")
    op.execute("DROP TYPE IF EXISTS ticket_priority")
    op.execute("DROP TYPE IF EXISTS user_role")
