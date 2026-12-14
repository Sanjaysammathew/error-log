from app.core.security import hash_password
from app.exceptions.custom_exceptions import (
    PermissionDeniedError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.models.enums import UserRole
from app.models.user import user
from app.repositories.interfaces.user_interface import UserInterface
from app.schemas.userSchema import UserCreate, UserUpdate


class UserService:
    """Apply business rules for user operations.

        The service coordinates validation and the required data access.
    """
    def __init__(self, user_repository: UserInterface) -> None:
        """Initialize the user service with its collaborators.

            These dependencies provide data access and related business services.
        """
        self.user_repository = user_repository

    async def register_user(self, user_data: UserCreate) -> user:
        """Create a user account from validated registration data.

            The service stores the account and performs required onboarding steps.
        """
        existing_user = await self.user_repository.get_by_username_or_email(
            user_data.username, user_data.email
        )
        if existing_user is not None:
            raise UserAlreadyExistsError

        created_user = await self.user_repository.create(
            user(
                username=user_data.username,
                email=user_data.email,
                hashed_password=hash_password(user_data.password),
                role=UserRole.EMPLOYEE,
                department=user_data.department,
            )
        )
        return created_user

    async def list_users(self, page: int = 1, size: int = 10) -> dict:
        """Retrieve a paginated list of user accounts.

            The service combines the selected users with pagination information.
        """
        offset = (page - 1) * size
        users = await self.user_repository.get_all(offset, size)
        total_count = await self.user_repository.count_all()
        return {
            "items": users,
            "total": total_count,
            "page": page,
            "size": size,
        }

    async def get_user(self, user_id: int) -> user:
        """Find the user account needed by the operation.

            The service returns the matching account or reports that it is missing.
        """
        existing_user = await self.user_repository.get_by_id(user_id)
        if existing_user is None:
            raise UserNotFoundError
        return existing_user

    async def update_user(self, user_id: int, user_data: UserUpdate) -> user:
        """Update an existing user account.

            The service applies allowed account changes and returns the updated user.
        """
        target = await self.get_user(user_id)
        self._ensure_employee_account(target)
        changes = user_data.model_dump(exclude_unset=True)
        if "username" in changes or "email" in changes:
            duplicate = await self.user_repository.get_by_username_or_email(
                changes.get("username", target.username),
                changes.get("email", target.email),
                exclude_id=target.id,
            )
            if duplicate is not None:
                raise UserAlreadyExistsError
        if "password" in changes:
            changes["hashed_password"] = hash_password(changes.pop("password"))
        return await self.user_repository.update(user_id, changes)

    async def deactivate_user(self, user_id: int) -> user:
        """Deactivate user while preserving its stored record.

            This prevents it from being treated as active by the application.
        """
        target = await self.get_user(user_id)
        self._ensure_employee_account(target)
        return await self.user_repository.update(user_id, {"is_active": False})

    async def activate_user(self, user_id: int) -> user:
        """Reactivate a preserved user account."""
        target = await self.get_user(user_id)
        self._ensure_employee_account(target)
        return await self.user_repository.update(user_id, {"is_active": True})

    @staticmethod
    def _ensure_employee_account(target: user) -> None:
        if target.role == UserRole.ADMIN:
            raise PermissionDeniedError("Admin account cannot be modified")
