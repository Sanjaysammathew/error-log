import importlib.util
from pathlib import Path

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError


MIGRATION_PATH = (
    Path(__file__).resolve().parents[2]
    / "alembic"
    / "versions"
    / "20261214_0005_case_insensitive_user_identity.py"
)
SPEC = importlib.util.spec_from_file_location(
    "case_insensitive_user_identity", MIGRATION_PATH
)
MIGRATION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MIGRATION)


@pytest.mark.parametrize(
    ("column", "first", "second"),
    [
        ("username", "Alice", "alice"),
        ("email", "Alice@example.com", "ALICE@example.com"),
    ],
)
def test_migration_reports_existing_duplicates_without_deleting_rows(
    column, first, second
):
    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE users "
                "(id INTEGER PRIMARY KEY, username TEXT, email TEXT)"
            )
        )
        connection.execute(
            text(
                "INSERT INTO users (username, email) VALUES "
                "(:username1, :email1), (:username2, :email2)"
            ),
            {
                "username1": first if column == "username" else "alice1",
                "email1": first if column == "email" else "alice1@example.com",
                "username2": second if column == "username" else "alice2",
                "email2": second if column == "email" else "alice2@example.com",
            },
        )

        with pytest.raises(RuntimeError, match="Resolve these rows manually"):
            MIGRATION._assert_no_case_insensitive_duplicates(
                connection, column
            )

        assert connection.execute(
            text("SELECT COUNT(*) FROM users")
        ).scalar_one() == 2
    engine.dispose()


def test_migration_creates_case_insensitive_unique_indexes():
    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE users "
                "(id INTEGER PRIMARY KEY, username TEXT, email TEXT)"
            )
        )
        with Operations.context(MigrationContext.configure(connection)):
            MIGRATION.upgrade()

        connection.execute(
            text(
                "INSERT INTO users (username, email) "
                "VALUES ('Alice', 'alice@example.com')"
            )
        )
        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    "INSERT INTO users (username, email) "
                    "VALUES ('alice', 'other@example.com')"
                )
            )
        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    "INSERT INTO users (username, email) "
                    "VALUES ('Other', 'ALICE@example.com')"
                )
            )
    engine.dispose()
