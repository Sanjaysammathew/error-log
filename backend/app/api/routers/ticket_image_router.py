from fastapi import APIRouter, Depends, File, UploadFile, status

from app.api.dependency.dependencies import (
    get_ticket_image_service,
    require_roles,
)
from app.models.enums import UserRole
from app.models.user import user
from app.schemas.error_ticketSchema import TicketResponse
from app.services.ticket_image_service import TicketImageService

router = APIRouter(prefix="/tickets", tags=["ticket images"])


@router.post(
    "/{ticket_id}/image",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_ticket_image(
    ticket_id: int,
    file: UploadFile = File(...),
    image_service: TicketImageService = Depends(get_ticket_image_service),
    current_user: user = Depends(
        require_roles(UserRole.EMPLOYEE)
    ),
) -> TicketResponse:
    """Upload an image file and associate it with the specified ticket.

        The authenticated user's access to the ticket is checked before storage.
        Return the image metadata, such as its ID and stored location.
    """
    return await image_service.upload_image(ticket_id, file, current_user, current_user.id)


@router.delete(
    "/{ticket_id}/image",
    response_model=TicketResponse,
)
async def delete_ticket_image(
    ticket_id: int,
    image_service: TicketImageService = Depends(get_ticket_image_service),
    current_user: user = Depends(require_roles(UserRole.EMPLOYEE)),
) -> TicketResponse:
    """Remove an image only for its employee owner."""
    return await image_service.delete_image(ticket_id, current_user)
