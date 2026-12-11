from fastapi import APIRouter, Depends, Query

from app.api.dependency.dependencies import get_history_service, require_roles
from app.models.enums import UserRole
from app.models.user import user
from app.schemas.ticket_historySchema import TicketHistoryListResponse
from app.services.history_service import HistoryService

router = APIRouter(tags=["history"])


@router.get("/tickets/{ticket_id}/history", response_model=TicketHistoryListResponse)
async def get_ticket_history(
    ticket_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    service: HistoryService = Depends(get_history_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> TicketHistoryListResponse:
    """Retrieve a page of audit entries for one ticket."""
    return await service.get_history(page, size, ticket_id)


@router.get("/history", response_model=TicketHistoryListResponse)
async def get_all_history(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    ticket_id: int | None = Query(default=None),
    service: HistoryService = Depends(get_history_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> TicketHistoryListResponse:
    """Retrieve paginated audit entries, optionally filtered by ticket."""
    return await service.get_history(page, size, ticket_id)
