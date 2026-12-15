"""Track latest ticket activity and role-level read timestamps."""

import sqlalchemy as sa

from alembic import op

revision = "20261214_0003"
down_revision = "20261211_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("error_tickets") as batch_op:
        batch_op.add_column(
            sa.Column("last_activity_at", sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.add_column(
            sa.Column("last_activity_by_id", sa.Integer(), nullable=True)
        )
        batch_op.add_column(
            sa.Column("last_activity_type", sa.String(length=32), nullable=True)
        )
        batch_op.add_column(
            sa.Column("admin_seen_at", sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.add_column(
            sa.Column("employee_seen_at", sa.DateTime(timezone=True), nullable=True)
        )
        batch_op.create_foreign_key(
            "fk_error_tickets_last_activity_by_id_users",
            "users",
            ["last_activity_by_id"],
            ["id"],
        )

    op.execute(
        sa.text(
            "UPDATE error_tickets "
            "SET last_activity_at = updated_at "
            "WHERE last_activity_at IS NULL"
        )
    )

    with op.batch_alter_table("error_tickets") as batch_op:
        batch_op.alter_column(
            "last_activity_at",
            existing_type=sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        )

    op.create_index(
        "ix_error_tickets_last_activity_at_id",
        "error_tickets",
        ["last_activity_at", "id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_error_tickets_last_activity_at_id", table_name="error_tickets"
    )
    with op.batch_alter_table("error_tickets") as batch_op:
        batch_op.drop_constraint(
            "fk_error_tickets_last_activity_by_id_users", type_="foreignkey"
        )
        batch_op.drop_column("employee_seen_at")
        batch_op.drop_column("admin_seen_at")
        batch_op.drop_column("last_activity_type")
        batch_op.drop_column("last_activity_by_id")
        batch_op.drop_column("last_activity_at")
