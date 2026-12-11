from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.database.session import sessionLocal
from app.models.enums import UserRole
from app.models.user import user as UserModel
from app.repositories.implementations import UserRepository


async def create_admin() -> str:
    """Create the initial administrator account for the application.

        This setup task stores the account with administrator permissions.
    """
    if (
        settings.ADMIN_USERNAME is None
        or settings.ADMIN_EMAIL is None
        or settings.ADMIN_PASSWORD is None
    ):
        raise RuntimeError(
            "ADMIN_USERNAME, ADMIN_EMAIL, and ADMIN_PASSWORD must be configured"
        )

    async with sessionLocal() as db:
        repository = UserRepository(db)
        admins = await repository.get_admins()
        if len(admins) > 1:
            raise RuntimeError("More than one admin account exists")
        existing_admin = admins[0] if admins else None
        matching_user = await repository.get_by_username_or_email(
            settings.ADMIN_USERNAME, settings.ADMIN_EMAIL
        )
        if matching_user is not None and (
            existing_admin is None or matching_user.id != existing_admin.id
        ):
            raise RuntimeError(
                "Configured admin username or email belongs to another user"
            )

        password = settings.ADMIN_PASSWORD.get_secret_value()
        if existing_admin is not None:
            email = settings.ADMIN_EMAIL.lower()
            if (
                existing_admin.username == settings.ADMIN_USERNAME
                and existing_admin.email == email
                and existing_admin.is_active
                and verify_password(password, existing_admin.hashed_password)
            ):
                return "exists"

            await repository.update(
                existing_admin.id,
                {
                    "username": settings.ADMIN_USERNAME,
                    "email": email,
                    "hashed_password": hash_password(password),
                    "is_active": True,
                },
            )
            return "updated"

        await repository.create(
            UserModel(
                username=settings.ADMIN_USERNAME,
                email=settings.ADMIN_EMAIL.lower(),
                hashed_password=hash_password(password),
                role=UserRole.ADMIN,
            )
        )
        return "created"
