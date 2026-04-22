"""Admin service endpoints.

TODO: The admin service currently accesses auth_db directly for simplicity.
This can be refactored to make HTTP calls to the auth service's internal
endpoints later.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from passlib.context import CryptContext
from sqlalchemy import func, select

from app.dependencies import AdminUser, DbSession
from app.models import User
from app.schemas import (
    AdminCreateUserRequest,
    AdminUpdateUserRequest,
    UserResponse,
)
from shared.auth import TokenData
from shared.errors import conflict_error, not_found_error
from shared.schemas import HealthResponse, PaginatedResponse

router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.get("/api/admin/users", response_model=PaginatedResponse[UserResponse])
async def list_users(
    db: DbSession,
    admin: TokenData = AdminUser,
    page: int = 1,
    limit: int = 20,
    role: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
):
    query = select(User)
    count_query = select(func.count()).select_from(User)

    if role is not None:
        query = query.where(User.role == role)
        count_query = count_query.where(User.role == role)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
        count_query = count_query.where(User.is_active == is_active)
    if search:
        search_filter = User.name.ilike(f"%{search}%") | User.email.ilike(f"%{search}%")
        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit).order_by(User.created_at.desc())
    result = await db.execute(query)
    users = list(result.scalars().all())

    user_responses = [UserResponse.model_validate(u) for u in users]
    return PaginatedResponse.create(
        data=user_responses,
        total=total,
        page=page,
        limit=limit,
    )


@router.get("/api/admin/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: DbSession,
    admin: TokenData = AdminUser,
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise not_found_error("User not found")
    return UserResponse.model_validate(user)


@router.post("/api/admin/users", response_model=UserResponse, status_code=201)
async def create_user(
    body: AdminCreateUserRequest,
    db: DbSession,
    admin: TokenData = AdminUser,
):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise conflict_error("Email already registered")

    user = User(
        email=body.email,
        password=pwd_context.hash(body.password),
        name=body.name,
        role=body.role,
        department=body.department,
        start_date=body.start_date,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


@router.put("/api/admin/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    body: AdminUpdateUserRequest,
    db: DbSession,
    admin: TokenData = AdminUser,
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise not_found_error("User not found")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


@router.delete("/api/admin/users/{user_id}", response_model=UserResponse)
async def deactivate_user(
    user_id: str,
    db: DbSession,
    admin: TokenData = AdminUser,
):
    if user_id == admin.user_id:
        raise HTTPException(status_code=400, detail="Cannot deactivate your own account")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise not_found_error("User not found")

    user.is_active = False
    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        service="admin-service",
        timestamp=datetime.now(timezone.utc),
    )
