"""Auth service endpoints."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Request
from jose import jwt

from app.config import settings
from app.crud import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    verify_password,
)
from app.dependencies import CurrentUser, DbSession
from app.schemas import (
    LoginResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
    UserUpdateRequest,
    ValidateUserResponse,
)
from shared.errors import conflict_error, not_found_error, unauthorized_error
from shared.schemas import HealthResponse

router = APIRouter()


def create_access_token(user_id: str, email: str, role: str, secret: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(days=settings.jwt_expires_days)
    payload = {
        "user_id": user_id,
        "email": email,
        "role": role,
        "exp": expire,
    }
    return jwt.encode(payload, secret, algorithm="HS256")


@router.post("/api/auth/register", response_model=LoginResponse, status_code=201)
async def register(body: UserRegisterRequest, request: Request, db: DbSession):
    existing = await get_user_by_email(db, body.email)
    if existing:
        raise conflict_error("Email already registered")

    user = await create_user(
        db,
        email=body.email,
        password=body.password,
        name=body.name,
        department=body.department,
        start_date=body.start_date,
    )
    token = create_access_token(user.id, user.email, user.role, request.app.state.jwt_secret)
    return LoginResponse(token=token, user=UserResponse.model_validate(user))


@router.post("/api/auth/login", response_model=LoginResponse)
async def login(body: UserLoginRequest, request: Request, db: DbSession):
    user = await get_user_by_email(db, body.email)
    if not user or not verify_password(body.password, user.password):
        raise unauthorized_error("Invalid email or password")
    if not user.is_active:
        raise unauthorized_error("Account is deactivated")

    token = create_access_token(user.id, user.email, user.role, request.app.state.jwt_secret)
    return LoginResponse(token=token, user=UserResponse.model_validate(user))


@router.post("/api/auth/logout")
async def logout(current_user: CurrentUser):
    return {"message": "Logged out successfully"}


@router.get("/api/auth/me", response_model=UserResponse)
async def get_profile(current_user: CurrentUser, db: DbSession):
    user = await get_user_by_id(db, current_user.user_id)
    if not user:
        raise not_found_error("User not found")
    return UserResponse.model_validate(user)


@router.put("/api/auth/me", response_model=UserResponse)
async def update_profile(
    body: UserUpdateRequest,
    current_user: CurrentUser,
    db: DbSession,
):
    user = await get_user_by_id(db, current_user.user_id)
    if not user:
        raise not_found_error("User not found")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    await db.flush()
    await db.refresh(user)
    return UserResponse.model_validate(user)


@router.get("/api/auth/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, db: DbSession):
    """Internal endpoint: get user by ID."""
    user = await get_user_by_id(db, user_id)
    if not user:
        raise not_found_error("User not found")
    return UserResponse.model_validate(user)


@router.get("/api/auth/users/validate/{user_id}", response_model=ValidateUserResponse)
async def validate_user(user_id: str, db: DbSession):
    """Internal endpoint: validate user exists and return basic info."""
    user = await get_user_by_id(db, user_id)
    if not user:
        raise not_found_error("User not found")
    return ValidateUserResponse.model_validate(user)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        service=settings.service_name,
        timestamp=datetime.now(timezone.utc),
    )
