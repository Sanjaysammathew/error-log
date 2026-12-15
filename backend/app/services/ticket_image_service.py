from datetime import datetime, timezone

from fastapi import UploadFile

from app.exceptions.custom_exceptions import TicketConflictError
from app.models.enums import TicketHistoryAction
from app.models.error_ticket import ErrorTickets
from app.models.ticket_history import TicketHistory
from app.models.user import user
from app.repositories.interfaces.ticket_interface import TicketInterface
from app.scripts.file_handler import delete_image, save_image
from app.services.ticket_rules import EMPLOYEE_CAN_MODIFY, ensure_status
from app.services.ticket_service import TicketService


class TicketImageService:
    """Apply business rules for ticketimage operations.

    The service coordinates validation and the required data access.
    """

    def __init__(
        self,
        ticket_repository: TicketInterface,
        ticket_service: TicketService,
    ) -> None:
        """Initialize the ticketimage service with its collaborators.

        These dependencies provide data access and related business services.
        """
        self.ticket_repository = ticket_repository
        self.ticket_service = ticket_service

    async def upload_image(
        self,
        ticket_id: int,
        upload_file: UploadFile,
        current_user: user,
        owner_id: int | None,
    ) -> ErrorTickets:
        """Store an uploaded image and associate it with an eligible ticket."""
        ticket = await self.ticket_service.get_ticket_by_id(
            ticket_id, owner_id, current_user
        )
        ensure_status(ticket, EMPLOYEE_CAN_MODIFY, "upload image")
        if ticket.image_path:
            raise TicketConflictError("A ticket can have only one image")

        file_path, _ = await save_image(upload_file)
        ticket.image_path = file_path
        ticket.last_activity_at = datetime.now(timezone.utc)
        ticket.last_activity_by_id = current_user.id
        ticket.last_activity_type = "image_uploaded"
        ticket.last_activity_by = current_user
        ticket._has_unread = False
        history = TicketHistory(
            ticket_id=ticket.id,
            action=TicketHistoryAction.IMAGE_UPLOADED,
            field_name="image_path",
            new_value=file_path,
            changed_by_id=current_user.id,
        )
        try:
            return await self.ticket_repository.save_ticket(ticket, [history])
        except Exception:
            await delete_image(file_path)
            raise

    async def delete_image(
        self,
        ticket_id: int,
        current_user: user,
    ) -> ErrorTickets:
        """Remove an employee-owned ticket image after its DB change commits."""
        ticket = await self.ticket_service.get_ticket_by_id(
            ticket_id, current_user.id, current_user
        )
        ensure_status(ticket, EMPLOYEE_CAN_MODIFY, "delete image")
        if not ticket.image_path:
            return ticket
        old_path = ticket.image_path
        ticket.image_path = None
        ticket.last_activity_at = datetime.now(timezone.utc)
        ticket.last_activity_by_id = current_user.id
        ticket.last_activity_type = "image_deleted"
        ticket.last_activity_by = current_user
        ticket._has_unread = False
        history = TicketHistory(
            ticket_id=ticket.id,
            action=TicketHistoryAction.IMAGE_DELETED,
            field_name="image_path",
            previous_value=old_path,
            changed_by_id=current_user.id,
        )
        saved = await self.ticket_repository.save_ticket(ticket, [history])
        await delete_image(old_path)
        return saved
