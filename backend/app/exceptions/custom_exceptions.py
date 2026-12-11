class AppError(Exception):
    """Base class for application errors with a safe client-facing message."""

    default_message = "An application error occurred"

    def __init__(self, message: str | None = None) -> None:
        """Initialize the apperror error with its client-facing message.

            The message is retained for logging and API error handling.
        """
        self.message = message or self.default_message
        super().__init__(self.message)


class UserAlreadyExistsError(AppError):
    """Raised when a username or email is already registered."""

    default_message = "Username or email is already registered"


class InvalidCredentialsError(AppError):
    """Raised when login credentials are invalid."""

    default_message = "Incorrect username/email or password"


class InvalidTicketDataError(AppError):
    """Raised when ticket values cannot be persisted."""

    default_message = "Invalid ticket data"


class InvalidTokenError(AppError):
    """Raised when an access token is invalid."""

    default_message = "Could not validate credentials"


class PermissionDeniedError(AppError):
    """Raised when a user lacks the required role."""

    default_message = "You do not have permission to perform this action"


class UserNotFoundError(AppError):
    """Represent an attempt to access a user account that does not exist.

        The exception is translated into a not-found API response.
    """
    default_message = "User not found"


class TicketCreationError(AppError):
    """Represent a failure to create a support ticket.

        The exception is translated into a ticket creation error response.
    """
    default_message = "Ticket could not be created"


class TicketConflictError(AppError):
    """Represent a conflict while saving a ticket."""

    default_message = "Ticket could not be updated because of a conflict"


class TicketNotFoundError(AppError):
    """Represent an attempt to access a ticket that does not exist.

        The exception is translated into a not-found API response.
    """
    default_message = "Ticket not found"


class InvalidTicketStatusTransitionError(AppError):
    """Represent a ticket status change that is not allowed by its workflow."""

    default_message = "This ticket status transition is not allowed"


class EmailDeliveryError(AppError):
    """Represent a failure while delivering an email notification.

        The exception is translated into an email delivery error response.
    """
    default_message = "Email notification could not be sent"


class InvalidImageError(AppError):
    """Represent an uploaded image that fails validation.

        The exception is translated into a request validation error.
    """
    default_message = "Invalid image"


class ImageTooLargeError(AppError):
    """Represent an uploaded image larger than the configured limit."""

    default_message = "Image exceeds the maximum size of 2 MB"


class ImageStorageError(AppError):
    """Represent a failure while storing or reading an image file.

        The exception indicates that image storage could not complete.
    """
    default_message = "Image storage operation failed"




