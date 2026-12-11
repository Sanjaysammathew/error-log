from fastapi import FastAPI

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
from app.exceptions.handlers import (
    app_error_handler,
    email_delivery_handler,
    image_storage_handler,
    image_validation_handler,
    image_too_large_handler,
    invalid_credentials_handler,
    invalid_ticket_data_handler,
    invalid_ticket_status_transition_handler,
    invalid_token_handler,
    permission_denied_handler,
    ticket_conflict_handler,
    ticket_creation_handler,
    ticket_not_found_handler,
    user_already_exists_handler,
    user_not_found_handler,
)


def register_exception_handlers(app: FastAPI) -> None:
    """Register application exception handlers on the FastAPI app."""
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(UserAlreadyExistsError, user_already_exists_handler)
    app.add_exception_handler(InvalidCredentialsError, invalid_credentials_handler)
    app.add_exception_handler(InvalidTokenError, invalid_token_handler)
    app.add_exception_handler(PermissionDeniedError, permission_denied_handler)
    app.add_exception_handler(UserNotFoundError, user_not_found_handler)
    app.add_exception_handler(TicketCreationError, ticket_creation_handler)
    app.add_exception_handler(TicketConflictError, ticket_conflict_handler)
    app.add_exception_handler(InvalidTicketDataError, invalid_ticket_data_handler)
    app.add_exception_handler(TicketNotFoundError, ticket_not_found_handler)
    app.add_exception_handler(
        InvalidTicketStatusTransitionError,
        invalid_ticket_status_transition_handler,
    )
    app.add_exception_handler(EmailDeliveryError, email_delivery_handler)
    app.add_exception_handler(InvalidImageError, image_validation_handler)
    app.add_exception_handler(ImageTooLargeError, image_too_large_handler)
    app.add_exception_handler(ImageStorageError, image_storage_handler)
