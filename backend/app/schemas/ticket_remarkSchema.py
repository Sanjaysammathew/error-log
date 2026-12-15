from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import UserRole
from app.schemas.validators import validate_text_has_alphanumeric


class RemarkUser(BaseModel):
    id: int
    username: str
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


class RemarkCreate(BaseModel):
    """Validate the content of a new ticket remark.

        The schema contains the information accepted when adding a remark.
    """
    remark: str = Field(..., min_length=1, max_length=2000)

    model_config = ConfigDict(str_strip_whitespace=True)

    @field_validator("remark")
    @classmethod
    def remark_must_contain_a_letter_or_number(cls, value: str) -> str:
        validate_text_has_alphanumeric(value, "Remark")
        return value


class RemarkResponse(BaseModel):
    """Define a ticket remark as returned by the API.

        The schema includes remark content and its associated details.
    """
    id: int
    ticket_id: int
    ticket_number: str | None = None
    user_id: int
    user: RemarkUser
    remark: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RemarkListResponse(BaseModel):
    """Return one page of ticket remarks."""

    items: list[RemarkResponse]
    total: int
    page: int
    size: int
