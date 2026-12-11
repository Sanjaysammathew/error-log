"""Add accumulated due date extensions to tickets."""

from alembic import op
import sqlalchemy as sa


revision = "20261211_0002"
down_revision = "20261211_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "error_tickets",
        sa.Column("extended_days", sa.Integer(), server_default=sa.text("0"), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("error_tickets", "extended_days")
