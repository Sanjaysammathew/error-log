import logging

from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.exceptions.custom_exceptions import (
    AppError,
    EmailDeliveryError,
    ImageStorageError,
    InvalidCredentialsError,
    InvalidTicketDataError,
    InvalidImageError,
    ImageTooLargeError,
    InvalidTicketStatusTransitionError,
    InvalidTokenError,
    PermissionDeniedError,
    TicketConflictError,
    TicketCreationError,
    TicketNotFoundError,
    UserAlreadyExistsError,
    UserNotFoundError,
)

logger = logging.getLogger(__name__)


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    """Handle application errors without a dedicated handler."""
    logger.error(
        "Unhandled application error (%s) for %s %s",
        type(exc).__name__,
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": exc.message},
    )


async def user_already_exists_handler(
    request: Request, exc: UserAlreadyExistsError
) -> JSONResponse:
    """Handle the user already exists error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "User already exists error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message},
    )


async def invalid_credentials_handler(
    request: Request, exc: InvalidCredentialsError
) -> JSONResponse:
    """Handle the invalid credentials error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Invalid credentials error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": exc.message},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def invalid_token_handler(
    request: Request, exc: InvalidTokenError
) -> JSONResponse:
    """Handle the invalid token error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Invalid token error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": exc.message},
        headers={"WWW-Authenticate": "Bearer"},
    )


async def permission_denied_handler(
    request: Request, exc: PermissionDeniedError
) -> JSONResponse:
    """Handle the permission denied error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Permission denied error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"detail": exc.message},
    )


async def user_not_found_handler(
    request: Request, exc: UserNotFoundError
) -> JSONResponse:
    """Handle the user not found error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "User not found error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.message},
    )


async def ticket_creation_handler(
    request: Request, exc: TicketCreationError
) -> JSONResponse:
    """Handle the ticket creation error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Ticket creation error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message},
    )


async def ticket_conflict_handler(
    request: Request, exc: TicketConflictError
) -> JSONResponse:
    """Return a conflict response for a ticket write conflict."""
    logger.error(
        "Ticket conflict for %s %s",
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message},
    )


async def invalid_ticket_data_handler(
    request: Request, exc: InvalidTicketDataError
) -> JSONResponse:
    """Return a client error for invalid ticket data."""
    logger.info("Invalid ticket data for %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.message},
    )


async def ticket_not_found_handler(
    request: Request, exc: TicketNotFoundError
) -> JSONResponse:
    """Handle the ticket not found error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Ticket not found error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": exc.message},
    )


async def invalid_ticket_status_transition_handler(
    request: Request, exc: InvalidTicketStatusTransitionError
) -> JSONResponse:
    """Handle a ticket status transition rejected by the workflow."""
    logger.info(
        "Invalid ticket status transition for %s %s",
        request.method,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.message},
    )


async def email_delivery_handler(
    request: Request, exc: EmailDeliveryError
) -> JSONResponse:
    """Handle the email delivery error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Email delivery error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_502_BAD_GATEWAY,
        content={"detail": exc.message},
    )


async def image_validation_handler(
    request: Request, exc: InvalidImageError
) -> JSONResponse:
    """Handle the image validation error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Image validation error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST, content={"detail": exc.message}
    )


async def image_too_large_handler(
    request: Request, exc: ImageTooLargeError
) -> JSONResponse:
    """Return 413 for an image that exceeds the size limit."""
    logger.info("Oversized image upload for %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        content={"detail": exc.message},
    )


async def image_storage_handler(
    request: Request, exc: ImageStorageError
) -> JSONResponse:
    """Handle the image storage error for an HTTP request.

        The handler logs the failure and returns the matching error response.
    """
    logger.error(
        "Image storage error (%s) for %s %s",
        type(exc).__name__, request.method, request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": exc.message},
    )




