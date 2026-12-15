from fastapi import APIRouter, Depends, Path, Query, status

from app.api.dependency.dependencies import get_ticket_service, require_roles
from app.models.enums import TicketStatus, UserRole
from app.models.user import user
from app.schemas.error_ticketSchema import (
    EmployeeTicketUpdate,
    ExtendDueDate,
    TicketCreate,
    TicketListResponse,
    TicketResponse,
    TicketUnreadCountResponse,
    TicketUpdate,
    TicketUpdateStatus,
)
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(require_roles(UserRole.EMPLOYEE)),
) -> TicketResponse:
    """Create an open ticket for the authenticated employee."""
    return await ticket_service.create_ticket(ticket_data, current_user)


@router.get("/my", response_model=TicketListResponse)
async def get_my_tickets(
    page: int = Query(1, ge=1, le=2_147_483_647),
    size: int = Query(10, ge=1, le=100),
    overdue: bool = Query(False),
    ticket_status: TicketStatus | None = Query(default=None, alias="status"),
    ticket_number: str | None = Query(default=None, max_length=30),
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(require_roles(UserRole.EMPLOYEE)),
) -> TicketListResponse:
    """List the authenticated employee's tickets."""
    return await ticket_service.get_my_tickets(
        current_user.id, page, size, overdue, ticket_status,
        ticket_number,
    )


@router.get("/unread-count", response_model=TicketUnreadCountResponse)
async def get_unread_ticket_count(
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(
        require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)
    ),
) -> TicketUnreadCountResponse:
    """Return the number of unread tickets visible to the current user."""
    count = await ticket_service.get_unread_count(current_user)
    return TicketUnreadCountResponse(count=count)


@router.get("", response_model=TicketListResponse)
async def get_all_tickets(
    page: int = Query(1, ge=1, le=2_147_483_647),
    size: int = Query(10, ge=1, le=100),
    ticket_status: TicketStatus | None = Query(default=None, alias="status"),
    creator_active: bool | None = Query(default=None),
    overdue: bool = Query(False),
    ticket_number: str | None = Query(default=None, max_length=30),
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(require_roles(UserRole.ADMIN)),
) -> TicketListResponse:
    """List tickets for administrators, optionally filtered by status."""
    return await ticket_service.get_all_tickets(
        page,
        size,
        current_user,
        status=ticket_status,
        creator_active=creator_active,
        overdue=overdue,
        ticket_number=ticket_number,
    )


@router.post("/{ticket_id}/seen", status_code=status.HTTP_204_NO_CONTENT)
async def mark_ticket_seen(
    ticket_id: int = Path(..., ge=1, le=2_147_483_647),
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(
        require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)
    ),
) -> None:
    """Mark a ticket as seen by this user's role."""
    await ticket_service.mark_ticket_seen(ticket_id, current_user)


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket_by_id(
    ticket_id: int = Path(..., ge=1, le=2_147_483_647),
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(
        require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)
    ),
) -> TicketResponse:
    """Retrieve a ticket visible to its owner or an administrator."""
    owner_id = (
        current_user.id
        if current_user.role == UserRole.EMPLOYEE
        else None
    )
    return await ticket_service.get_ticket_by_id(
        ticket_id, owner_id, current_user
    )


@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_data: TicketUpdate,
    ticket_id: int = Path(..., ge=1, le=2_147_483_647),
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(require_roles(UserRole.ADMIN)),
) -> TicketResponse:
    """Update an administrator-editable ticket field."""
    return await ticket_service.update_ticket(
        ticket_id, ticket_data, current_user
    )


@router.patch("/my/{ticket_id}", response_model=TicketResponse)
async def update_my_ticket(
    data: EmployeeTicketUpdate,
    ticket_id: int = Path(..., ge=1, le=2_147_483_647),
    current_user: user = Depends(require_roles(UserRole.EMPLOYEE)),
    service: TicketService = Depends(get_ticket_service),
) -> TicketResponse:
    return await service.update_my_ticket(ticket_id, data, current_user)


@router.patch("/{ticket_id}/status", response_model=TicketResponse)
async def update_ticket_status(
    update_data: TicketUpdateStatus,
    ticket_id: int = Path(..., ge=1, le=2_147_483_647),
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(require_roles(UserRole.ADMIN)),
) -> TicketResponse:
    """Apply an allowed ticket status transition."""
    return await ticket_service.update_ticket_status(
        ticket_id, update_data.status, current_user
    )


@router.post("/{ticket_id}/extend-due-date", response_model=TicketResponse)
async def extend_due_date(
    data: ExtendDueDate,
    ticket_id: int = Path(..., ge=1, le=2_147_483_647),
    ticket_service: TicketService = Depends(get_ticket_service),
    current_user: user = Depends(require_roles(UserRole.ADMIN)),
) -> TicketResponse:
    return await ticket_service.extend_due_date(ticket_id, data, current_user)
