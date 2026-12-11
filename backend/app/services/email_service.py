import httpx

from app.core.config import settings
from app.exceptions.custom_exceptions import EmailDeliveryError
from app.models.error_ticket import ErrorTickets
from app.models.user import user


class EmailService:
    """Apply business rules for email operations.

        The service coordinates validation and the required data access.
    """
    MAILJET_SEND_URL = "https://api.mailjet.com/v3.1/send"

    def __init__(self) -> None:
        """Initialize the email service with its collaborators.

            These dependencies provide data access and related business services.
        """
        self.api_key = settings.MAILJET_API_KEY
        self.api_secret = (
            settings.MAILJET_API_SECRET.get_secret_value()
            if settings.MAILJET_API_SECRET is not None
            else None
        )
        self.sender_email = settings.MAILJET_FROM or settings.MAIL_FROM
        self.sender_name = settings.MAIL_FROM_NAME

    async def send_email(
        self,
        recipient_email: str,
        subject: str,
        text_part: str,
        html_part: str | None = None,
        sender_email: str | None = None,
    ) -> None:
        """Send a email notification.

            The service sends the prepared message through configured mail.
        """
        message_sender = sender_email or self.sender_email
        if not self.api_key or not self.api_secret or not message_sender:
            raise EmailDeliveryError("Mailjet email settings are not configured")

        message = {
            "From": {"Email": message_sender, "Name": self.sender_name},
            "To": [{"Email": recipient_email}],
            "Subject": subject,
            "TextPart": text_part,
        }
        if html_part is not None:
            message["HTMLPart"] = html_part

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    self.MAILJET_SEND_URL,
                    auth=(self.api_key, self.api_secret),
                    json={"Messages": [message]},
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise EmailDeliveryError(
                f"Mailjet rejected the email (HTTP {exc.response.status_code})"
            ) from exc
        except httpx.RequestError as exc:
            raise EmailDeliveryError("Mailjet could not be reached") from exc

    async def send_ticket_created(self, ticket: ErrorTickets) -> None:
        """Send a ticket created notification.

            The service sends the prepared message through configured mail.
        """
        if ticket.created_by is None:
            raise EmailDeliveryError("Ticket owner is unavailable for notification")
        await self.send_email(
            ticket.created_by.email,
            f"New ticket created: {ticket.ticket_number}",
            (
                f"A new ticket was created.\n\n"
                f"Ticket: {ticket.ticket_number}\n"
                f"Title: {ticket.title}\n"
                f"Status: {ticket.status}\n"
            ),
        )

    async def send_ticket_created_admin(
        self, ticket: ErrorTickets, admin: user
    ) -> None:
        """Notify the assigned administrator about a newly created ticket."""
        creator = ticket.created_by
        if creator is None:
            raise EmailDeliveryError("Ticket owner is unavailable for notification")
        await self.send_email(
            admin.email,
            f"New ticket assigned: {ticket.ticket_number}",
            (
                f"A new ticket was assigned to you.\n\n"
                f"Ticket: {ticket.ticket_number}\n"
                f"Title: {ticket.title}\n"
                f"Created by: {creator.username}\n"
                f"Status: {ticket.status}\n"
            ),
        )

    async def send_ticket_closed(self, ticket: ErrorTickets) -> None:
        """Send a ticket closed notification.

            The service sends the prepared message through configured mail.
        """
        if ticket.created_by is None:
            raise EmailDeliveryError("Ticket owner is unavailable for notification")
        await self.send_email(
            ticket.created_by.email,
            f"Ticket closed: {ticket.ticket_number}",
            (
                f"Your ticket {ticket.ticket_number} has been closed.\n\n"
                f"Title: {ticket.title}\n"
                f"Status: {ticket.status}\n"
            ),
        )

    async def send_ticket_resolved(self, ticket: ErrorTickets) -> None:
        """Send a ticket resolved notification to its creator."""
        if ticket.created_by is None:
            raise EmailDeliveryError("Ticket owner is unavailable for notification")
        await self.send_email(
            ticket.created_by.email,
            f"Ticket resolved: {ticket.ticket_number}",
            (
                f"Your ticket {ticket.ticket_number} has been resolved.\n\n"
                f"Title: {ticket.title}\n"
                f"Status: {ticket.status}\n"
            ),
        )

    async def send_due_date_extended(self, ticket: ErrorTickets) -> None:
        if ticket.created_by is None:
            raise EmailDeliveryError("Ticket owner is unavailable for notification")
        await self.send_email(
            ticket.created_by.email,
            f"Due date updated: {ticket.ticket_number}",
            f"The due date for ticket {ticket.ticket_number} is now "
            f"{ticket.due_date:%d %b %Y %H:%M UTC}.",
        )

