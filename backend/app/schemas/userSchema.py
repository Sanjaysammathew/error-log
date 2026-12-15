from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

from app.models.enums import UserRole
from app.schemas.validators import (
    validate_department,
    validate_password,
    validate_username,
)


class UserBase(BaseModel):
    """Base model for user data."""

    username: str = Field(..., min_length=1, max_length=50)
    email: EmailStr = Field(..., max_length=100)
    department: str | None = Field(default=None, max_length=100)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("email", mode="before")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower() if isinstance(value, str) else value

    @field_validator("username")
    @classmethod
    def validate_username_format(cls, value: str) -> str:
        return validate_username(value)

    @field_validator("department")
    @classmethod
    def validate_department_format(cls, value: str | None) -> str | None:
        return validate_department(value)


class UserCreate(UserBase):
    """Validate the details required to create a user account.

        The schema contains the account fields accepted from administrators.
    """
    password: str = Field(..., min_length=8, max_length=15)

    @field_validator("password")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        return validate_password(value)


class UserUpdate(BaseModel):
    """Validate editable user account changes.

        The schema contains the account fields that administrators may update.
    """
    username: str | None = Field(default=None, min_length=1, max_length=50)
    email: EmailStr | None = Field(default=None, max_length=100)
    department: str | None = Field(default=None, max_length=100)
    password: str | None = Field(default=None, min_length=8, max_length=15)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("email", mode="before")
    @classmethod
    def lowercase_email(cls, value: str | None) -> str | None:
        return value.lower() if isinstance(value, str) else value

    @field_validator("username")
    @classmethod
    def validate_username_format(cls, value: str | None) -> str | None:
        return validate_username(value) if value is not None else value

    @field_validator("department")
    @classmethod
    def validate_department_format(cls, value: str | None) -> str | None:
        return validate_department(value)

    @field_validator("password")
    @classmethod
    def validate_new_password(cls, value: str | None) -> str | None:
        return validate_password(value)

    @model_validator(mode="after")
    def reject_null_non_nullable_fields(self) -> "UserUpdate":
        for field in ("username", "email", "password"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class UserResponse(UserBase):
    """Define the user account details returned by the API.

        The schema provides a consistent public representation of a user.
    """
    id: int
    role: UserRole
    created_at: datetime
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """Define a paginated list of users returned by the API.

        The schema combines user records with pagination information.
    """
    items: list[UserResponse]
    total: int
    page: int
    size: int
