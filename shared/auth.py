"""Authentication utilities: TokenData model, get_current_user, require_roles."""

from typing import Annotated, Optional

from fastapi import Depends, Header, HTTPException, status
from pydantic import BaseModel


class TokenData(BaseModel):
    """Represents the authenticated user data."""

    user_id: str
    email: str
    role: str


async def get_current_user(
    x_user_id: Annotated[Optional[str], Header()] = None,
    x_user_email: Annotated[Optional[str], Header()] = None,
    x_user_role: Annotated[Optional[str], Header()] = None,
) -> TokenData:
    """Extract user info from gateway-injected headers.

    Falls back to raising 401 if headers are missing.
    """
    if not x_user_id or not x_user_email or not x_user_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return TokenData(user_id=x_user_id, email=x_user_email, role=x_user_role)


def require_roles(*roles: str):
    """Return a dependency that checks whether the current user has one of the allowed roles."""

    async def _check_role(
        current_user: Annotated[TokenData, Depends(get_current_user)],
    ) -> TokenData:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return _check_role
