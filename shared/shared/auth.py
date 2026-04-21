"""JWT authentication utilities and FastAPI dependencies."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from jose import JWTError, jwt
from pydantic import BaseModel


class TokenData(BaseModel):
    user_id: str
    email: str
    role: str


def decode_token(token: str, secret: str) -> TokenData:
    """Decode a JWT token and return TokenData."""
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        user_id: str | None = payload.get("user_id")
        email: str | None = payload.get("email")
        role: str | None = payload.get("role")
        if user_id is None or email is None or role is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
        return TokenData(user_id=user_id, email=email, role=role)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )


def get_current_user(request: Request) -> TokenData:
    """FastAPI dependency that extracts and validates the Bearer token."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )
    token = auth_header.split(" ", 1)[1]
    secret = request.app.state.jwt_secret
    return decode_token(token, secret)


CurrentUser = Annotated[TokenData, Depends(get_current_user)]


def require_roles(*roles: str):
    """FastAPI dependency factory that checks if the current user has one of the required roles."""

    def role_checker(current_user: CurrentUser) -> TokenData:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{current_user.role}' is not authorized. Required: {', '.join(roles)}",
            )
        return current_user

    return Depends(role_checker)
