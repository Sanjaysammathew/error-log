from fastapi import APIRouter, Depends, Query, status

from app.api.dependency.dependencies import get_remark_service, require_roles
from app.models.enums import UserRole
from app.models.user import user
from app.schemas.ticket_remarkSchema import (
    RemarkCreate,
    RemarkListResponse,
    RemarkResponse,
)
from app.services.remark_service import RemarkService

router = APIRouter(prefix="/tickets", tags=["remarks"])


@router.post(
    "/{ticket_id}/remarks",
    response_model=RemarkResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_remark(
    ticket_id: int,
    data: RemarkCreate,
    service: RemarkService = Depends(get_remark_service),
    current_user: user = Depends(
        require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)
    ),
) -> RemarkResponse:
    """Add a comment or update to the specified ticket.

        The authenticated user's access to the ticket is checked before saving.
        Return the new remark, including its author and creation details.
    """
    owner_id = (
        current_user.id
        if current_user.role == UserRole.EMPLOYEE
        else None
    )
    return await service.add_remark(ticket_id, data, current_user, owner_id)


@router.get("/{ticket_id}/remarks", response_model=RemarkListResponse)
async def get_remarks(
    ticket_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    service: RemarkService = Depends(get_remark_service),
    current_user: user = Depends(
        require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)
    ),
) -> RemarkListResponse:
    """Retrieve the discussion remarks attached to a ticket.

        The authenticated user's access to the ticket is checked by the service.
        Return the remarks as a list, including their authors and timestamps.
    """
    owner_id = (
        current_user.id
        if current_user.role == UserRole.EMPLOYEE
        else None
    )
    return await service.get_remarks(ticket_id, owner_id, page, size)
