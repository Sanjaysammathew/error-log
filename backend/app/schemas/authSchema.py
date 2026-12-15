
from pydantic import BaseModel


class Token(BaseModel):
    """Represent the access token returned after sign-in.

        The schema describes the bearer token response used by API clients.
    """

    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Represent identity information decoded from an access token.

        The schema provides the authenticated user's token claims.
    """

    email: str | None = None
