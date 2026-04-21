from fastapi import Depends, HTTPException, Request, status
from jose import JWTError, jwt
from pydantic import BaseModel


class TokenData(BaseModel):
    user_id: str
    email: str
    role: str


def get_current_user(request: Request) -> TokenData:
    user_id = request.headers.get("X-User-Id")
    email = request.headers.get("X-User-Email")
    role = request.headers.get("X-User-Role")

    if user_id and email and role:
        return TokenData(user_id=user_id, email=email, role=role)

    authorization = request.headers.get("Authorization")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    token = authorization.removeprefix("Bearer ")
    try:
        secret_key = request.app.state.jwt_secret if hasattr(request.app.state, "jwt_secret") else "change-me"
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
        return TokenData(
            user_id=payload.get("sub", ""),
            email=payload.get("email", ""),
            role=payload.get("role", "recruit"),
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )


def require_roles(*roles: str):
    def dependency(current_user: TokenData = Depends(get_current_user)) -> TokenData:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return dependency
