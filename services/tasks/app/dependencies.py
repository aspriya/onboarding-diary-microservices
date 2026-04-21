from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from shared.auth import TokenData, decode_jwt

security = HTTPBearer(auto_error=False)


def get_current_user_from_headers(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> TokenData:
    user_id = request.headers.get("X-User-Id")
    email = request.headers.get("X-User-Email")
    role = request.headers.get("X-User-Role")

    if user_id and email and role:
        return TokenData(user_id=user_id, email=email, role=role)

    if credentials is not None:
        return decode_jwt(credentials.credentials, request.app.state.jwt_secret)

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
    )
