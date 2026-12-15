from fastapi import APIRouter, Depends, Path, Query, status

from app.api.dependency.dependencies import get_user_service, require_roles
from app.models.enums import UserRole
from app.models.user import user
from app.schemas.userSchema import (
    UserCreate,
    UserListResponse,
    UserResponse,
    UserUpdate,
)
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> user:
    """Create a user account from the submitted account details.

        Only administrators can register users through this endpoint. Return the
        created user's profile, including the ID assigned to the new account.
    """
    return await user_service.register_user(user_data)


@router.get("", response_model=UserListResponse)
async def list_users(
    page: int = Query(1, ge=1, le=2_147_483_647),
    size: int = Query(10, ge=1, le=100),
    user_service: UserService = Depends(get_user_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> UserListResponse:
    """Retrieve a page of user accounts for account administration.

        Only administrators can access this endpoint. Use `page` and `size` to
        control the result window; the response includes the users and paging data.
    """
    return await user_service.list_users(page, size)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int = Path(..., ge=1, le=2_147_483_647),
    user_service: UserService = Depends(get_user_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> user:
    """Retrieve one user profile by account ID.

        Only administrators can access this endpoint. Return the user's account
        details, or an error if no account exists for the supplied ID.
    """
    return await user_service.get_user(user_id)


@router.patch("/{user_id}", response_model=UserResponse)
async def patch_user(
    user_data: UserUpdate,
    user_id: int = Path(..., ge=1, le=2_147_483_647),
    user_service: UserService = Depends(get_user_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> user:
    """Update the editable details of an existing user account.

        Only administrators can perform this operation. Submit the user data to be
        applied and receive the resulting profile in the response.
    """
    return await user_service.update_user(user_id, user_data)


@router.patch("/{user_id}/deactivate", response_model=UserResponse)
async def deactivate_user(
    user_id: int = Path(..., ge=1, le=2_147_483_647),
    user_service: UserService = Depends(get_user_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> user:
    """Deactivate a user account without removing its historical records.

        Only administrators can perform this operation. Return the user's profile
        with the account's updated inactive state.
    """
    return await user_service.deactivate_user(user_id)


@router.patch("/{user_id}/activate", response_model=UserResponse)
async def activate_user(
    user_id: int = Path(..., ge=1, le=2_147_483_647),
    user_service: UserService = Depends(get_user_service),
    _: user = Depends(require_roles(UserRole.ADMIN)),
) -> user:
    """Reactivate a preserved user account."""
    return await user_service.activate_user(user_id)
