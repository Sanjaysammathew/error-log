"""Enforce case-insensitive uniqueness for user names and emails."""

from collections import defaultdict

import sqlalchemy as sa

from alembic import op

revision = "20261214_0005"
down_revision = "20261214_0004"
branch_labels = None
depends_on = None


def _duplicate_groups(rows):
    groups = defaultdict(list)
    for user_id, value in rows:
        groups[value.lower()].append((user_id, value))
    return {
        normalized: values
        for normalized, values in groups.items()
        if len(values) > 1
    }


def _assert_no_case_insensitive_duplicates(connection, column):
    rows = connection.execute(
        sa.text(
            f"SELECT id, {column} FROM users "
            f"ORDER BY lower({column}), id"
        )
    ).all()
    duplicates = _duplicate_groups(rows)
    if not duplicates:
        return

    details = "; ".join(
        f"{column} {normalized!r} (user IDs: "
        f"{', '.join(str(user_id) for user_id, _ in values)})"
        for normalized, values in sorted(duplicates.items())
    )
    raise RuntimeError(
        "Cannot add case-insensitive user identity indexes because existing "
        f"duplicates were found: {details}. Resolve these rows manually and "
        "rerun the migration; no user rows were deleted."
    )


def upgrade() -> None:
    connection = op.get_bind()
    _assert_no_case_insensitive_duplicates(connection, "username")
    _assert_no_case_insensitive_duplicates(connection, "email")
    op.create_index(
        "uq_users_username_ci",
        "users",
        [sa.text("lower(username)")],
        unique=True,
    )
    op.create_index(
        "uq_users_email_ci",
        "users",
        [sa.text("lower(email)")],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_users_email_ci", table_name="users")
    op.drop_index("uq_users_username_ci", table_name="users")
