from contextlib import asynccontextmanager
from importlib import import_module
from unittest.mock import AsyncMock

import pytest
from pydantic import SecretStr

from app.models.enums import UserRole
from app.models.user import user
from app.repositories.implementations.user_repository import UserRepository

admin_seed = import_module("app.scripts.create_admin")


@pytest.mark.asyncio
async def test_admin_seed_updates_existing_admin_from_environment(monkeypatch):
    existing_admin = user(
        id=1,
        username="old-admin",
        email="old@example.com",
        hashed_password="old-hash",
        role=UserRole.ADMIN,
        is_active=False,
    )
    repository = AsyncMock(spec=UserRepository)
    repository.get_admins.return_value = [existing_admin]
    repository.get_by_username_or_email.return_value = existing_admin

    @asynccontextmanager
    async def session_context():
        yield object()

    monkeypatch.setattr(admin_seed, "sessionLocal", session_context)
    monkeypatch.setattr(admin_seed, "UserRepository", lambda _db: repository)
    monkeypatch.setattr(admin_seed.settings, "ADMIN_USERNAME", "new-admin")
    monkeypatch.setattr(admin_seed.settings, "ADMIN_EMAIL", "NEW@EXAMPLE.COM")
    monkeypatch.setattr(
        admin_seed.settings, "ADMIN_PASSWORD", SecretStr("new-admin-password")
    )
    monkeypatch.setattr(admin_seed, "verify_password", lambda *_args: False)
    monkeypatch.setattr(admin_seed, "hash_password", lambda _password: "new-hash")

    result = await admin_seed.create_admin()

    assert result == "updated"
    repository.update.assert_awaited_once_with(
        1,
        {
            "username": "new-admin",
            "email": "new@example.com",
            "hashed_password": "new-hash",
            "is_active": True,
        },
    )
    repository.create.assert_not_awaited()
