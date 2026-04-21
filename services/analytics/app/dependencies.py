from fastapi import Header, HTTPException
from pydantic import BaseModel


class CurrentUser(BaseModel):
    user_id: str
    email: str
    role: str


async def get_current_user(
    x_user_id: str = Header(...),
    x_user_email: str = Header(...),
    x_user_role: str = Header(...),
) -> CurrentUser:
    if not x_user_id or not x_user_role:
        raise HTTPException(status_code=401, detail="Missing user headers")
    return CurrentUser(user_id=x_user_id, email=x_user_email, role=x_user_role)


def resolve_user_id(current_user: CurrentUser, requested_user_id: str | None) -> str:
    """Resolve effective user_id. Recruits are always forced to their own id."""
    if current_user.role == "recruit":
        return current_user.user_id
    if requested_user_id:
        return requested_user_id
    return current_user.user_id


def require_manager_or_admin(current_user: CurrentUser) -> None:
    """Raise 403 if user is not manager or admin."""
    if current_user.role not in ("manager", "admin"):
        raise HTTPException(
            status_code=403, detail="Only managers and admins can access this resource"
        )


def build_forwarding_headers(current_user: CurrentUser) -> dict[str, str]:
    """Build headers for forwarding requests to downstream services."""
    return {
        "X-User-Id": current_user.user_id,
        "X-User-Email": current_user.email,
        "X-User-Role": current_user.role,
    }
