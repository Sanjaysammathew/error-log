from unittest.mock import AsyncMock

import pytest

from app.models.enums import UserRole
from app.models.user import user
from app.repositories.interfaces.user_interface import UserInterface
from app.services.auth_service import AuthService


@pytest.mark.asyncio
async def test_auth_service_lowercases_login_before_lookup(monkeypatch):
    repository = AsyncMock(spec=UserInterface)
    repository.get_by_username_or_email.return_value = user(
        id=1,
        username="admin",
        email="admin@example.com",
        hashed_password="hash",
        role=UserRole.ADMIN,
        is_active=True,
    )
    monkeypatch.setattr("app.services.auth_service.verify_password", lambda *_: True)

    await AuthService(repository).authenticate_user(
        "  ADMIN@EXAMPLE.COM  ", "secret"
    )

    repository.get_by_username_or_email.assert_awaited_once_with(
        "admin@example.com", "admin@example.com"
    )
