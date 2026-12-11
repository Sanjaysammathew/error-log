from collections.abc import Callable

import jwt
from fastapi import Depends
from jwt.exceptions import InvalidTokenError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import oauth2_scheme
from app.database.connection import get_db
from app.exceptions.custom_exceptions import InvalidTokenError as InvalidTokenAppError
from app.exceptions.custom_exceptions import PermissionDeniedError
from app.models.enums import UserRole
from app.models.user import user
from app.repositories.implementations import (
    TicketRepository,
    UserRepository,
)
from app.repositories.interfaces import (
    TicketInterface,
    UserInterface,
)
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.services.history_service import HistoryService
from app.services.remark_service import RemarkService
from app.services.ticket_image_service import TicketImageService
from app.services.ticket_service import TicketService
from app.services.user_service import UserService


def get_user_repository(
    db: AsyncSession = Depends(get_db),
) -> UserInterface:
    """Provide a user repository backed by the request's database session.

        FastAPI injects this dependency wherever a route needs user data access.
    """
    return UserRepository(db)


def get_auth_service(
    user_repository: UserInterface = Depends(get_user_repository),
) -> AuthService:
    """Provide the authentication service with its user repository.

        FastAPI injects the service into routes that handle sign-in.
    """
    return AuthService(user_repository)


def get_email_service() -> EmailService:
    """Provide the email service used to send application notifications.

        FastAPI injects it into routes that send account or ticket notifications.
    """
    return EmailService()


def get_ticket_repository(
    db: AsyncSession = Depends(get_db),
) -> TicketInterface:
    """Provide a ticket repository backed by the request's database session.

        FastAPI injects this dependency into ticket-related services.
    """
    return TicketRepository(db)


def get_ticket_service(
    ticket_repository: TicketInterface = Depends(get_ticket_repository),
    user_repository: UserInterface = Depends(get_user_repository),
    email_service: EmailService = Depends(get_email_service),
) -> TicketService:
    """Provide the ticket service with its repository and supporting services.

        FastAPI injects it into routes that create and manage tickets.
    """
    return TicketService(ticket_repository, user_repository, email_service)


def get_ticket_image_service(
    ticket_repository: TicketInterface = Depends(get_ticket_repository),
    ticket_service: TicketService = Depends(get_ticket_service),
) -> TicketImageService:
    """Provide the image service with its repository and file handling dependencies.

        FastAPI injects it into routes that upload or delete ticket images.
    """
    return TicketImageService(ticket_repository, ticket_service)


def get_remark_service(
    ticket_repository: TicketInterface = Depends(get_ticket_repository),
) -> RemarkService:
    """Provide the remark service with ticket data access.

        FastAPI injects it into routes that add or retrieve ticket remarks.
    """
    return RemarkService(ticket_repository)


def get_history_service(
    ticket_repository: TicketInterface = Depends(get_ticket_repository),
) -> HistoryService:
    """Provide the history service with ticket data access.

        FastAPI injects it into routes that retrieve status history.
    """
    return HistoryService(ticket_repository)


def get_user_service(
    user_repository: UserInterface = Depends(get_user_repository),
) -> UserService:
    """Provide the user service with its repository and notification dependencies.

        FastAPI injects it into routes that manage user accounts.
    """
    return UserService(user_repository)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    user_repository: UserInterface = Depends(get_user_repository),
) -> user:

    """Resolve the user authenticated by the request's access token.

        Invalid or missing credentials prevent access to protected routes.
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY.get_secret_value(),
            algorithms=[settings.JWT_ALGORITHM],
        )
        email = payload.get("sub")
        if not isinstance(email, str) or not email:
            raise InvalidTokenAppError
        if payload.get("type") != "access":
            raise InvalidTokenAppError
    except InvalidTokenError as exc:
        raise InvalidTokenAppError from exc

    current_user = await user_repository.get_by_email(email)
    if current_user is None or not current_user.is_active:
        raise InvalidTokenAppError

    return current_user


def require_roles(*allowed_roles: UserRole) -> Callable:
    """Create an access dependency that permits only specified user roles.

        Routes use it to enforce role-based authorization.
    """
    async def role_checker(
        current_user: user = Depends(get_current_user),
    ) -> user:
        """Check that the current user has one of the required roles.

            Requests from users without an allowed role are rejected.
        """
        if current_user.role not in allowed_roles:
            raise PermissionDeniedError
        return current_user

    return role_checker
