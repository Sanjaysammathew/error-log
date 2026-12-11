from unittest.mock import AsyncMock

import pytest

from app.exceptions.custom_exceptions import (
    PermissionDeniedError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.models.enums import UserRole
from app.models.user import user
from app.repositories.interfaces.user_interface import UserInterface
from app.schemas.userSchema import UserCreate, UserUpdate
from app.services.user_service import UserService


# Fixtures
@pytest.fixture
def user_repository():
    return AsyncMock(spec=UserInterface)


@pytest.fixture
def user_service(user_repository):
    return UserService(user_repository)


# 1. Register user successfully
@pytest.mark.asyncio
async def test_register_user(
    user_service,
    user_repository,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.services.user_service.hash_password",
        lambda _password: "hashed_password",
    )

    user_repository.get_by_username_or_email.return_value = None

    async def create_user(new_user):
        new_user.id = 3
        return new_user

    user_repository.create.side_effect = create_user

    data = UserCreate(
        username="john",
        email="john@example.com",
        password="password123",
        department="IT",
    )

    result = await user_service.register_user(data)

    assert result.id == 3
    assert result.username == "john"
    assert result.hashed_password == "hashed_password"
    user_repository.create.assert_awaited_once()
    assert user_repository.create.await_args.args[0].role == UserRole.EMPLOYEE


# 2. Duplicate user registration
@pytest.mark.asyncio
async def test_duplicate_user(
    user_service,
    user_repository,
):
    user_repository.get_by_username_or_email.return_value = user(
        id=1,
        username="john",
        email="john@example.com",
    )

    data = UserCreate(
        username="john",
        email="john@example.com",
        password="password123",
    )

    with pytest.raises(UserAlreadyExistsError):
        await user_service.register_user(data)

    user_repository.create.assert_not_awaited()


# 4. List users
@pytest.mark.asyncio
async def test_list_users(
    user_service,
    user_repository,
):
    user_repository.get_all.return_value = [
        user(id=1, username="john"),
        user(id=2, username="smith"),
    ]

    user_repository.count_all.return_value = 20

    result = await user_service.list_users(2, 10)

    assert len(result["items"]) == 2
    assert result["total"] == 20
    assert result["page"] == 2
    assert result["size"] == 10

    user_repository.get_all.assert_awaited_once_with(10, 10)


@pytest.mark.asyncio
async def test_get_missing_user_raises_not_found(user_service, user_repository):
    user_repository.get_by_id.return_value = None

    with pytest.raises(UserNotFoundError):
        await user_service.get_user(999)


# 5. Update user password
@pytest.mark.asyncio
async def test_update_user_password(
    user_service,
    user_repository,
    monkeypatch,
):
    existing_user = user(
        id=1,
        username="john",
        role=UserRole.EMPLOYEE,
    )

    user_repository.get_by_id.return_value = existing_user
    user_repository.update.return_value = existing_user

    monkeypatch.setattr(
        "app.services.user_service.hash_password",
        lambda _password: "new_hashed_password",
    )

    data = UserUpdate(password="newpassword123")

    result = await user_service.update_user(1, data)

    assert result.id == 1

    user_repository.update.assert_awaited_once_with(
        1,
        {"hashed_password": "new_hashed_password"},
    )


@pytest.mark.asyncio
async def test_admin_account_cannot_be_updated_or_activated_or_deactivated(
    user_service, user_repository
):
    admin = user(id=1, username="admin", role=UserRole.ADMIN)
    user_repository.get_by_id.return_value = admin

    operations = (
        user_service.update_user(1, UserUpdate(username="new-admin")),
        user_service.activate_user(1),
        user_service.deactivate_user(1),
    )
    for operation in operations:
        with pytest.raises(
            PermissionDeniedError, match="Admin account cannot be modified"
        ):
            await operation

    user_repository.update.assert_not_awaited()
