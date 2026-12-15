"""Add image deletion activity type."""

from alembic import op

revision = "20261214_0004"
down_revision = "20261214_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "ALTER TYPE ticket_history_action ADD VALUE IF NOT EXISTS 'image_deleted'"
    )


def downgrade() -> None:
    pass
