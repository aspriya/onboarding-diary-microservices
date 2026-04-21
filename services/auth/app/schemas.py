"""Pydantic schemas for auth service."""

import re
from datetime import date, datetime

from pydantic import BaseModel, EmailStr, field_validator


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    department: str | None = None
    start_date: date | None = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least 1 uppercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least 1 digit")
        return v

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) < 2 or len(v) > 100:
            raise ValueError("Name must be between 2 and 100 characters")
        return v


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserUpdateRequest(BaseModel):
    name: str | None = None
    department: str | None = None
    start_date: date | None = None
    theme_preference: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str | None) -> str | None:
        if v is not None and (len(v) < 2 or len(v) > 100):
            raise ValueError("Name must be between 2 and 100 characters")
        return v

    @field_validator("theme_preference")
    @classmethod
    def validate_theme(cls, v: str | None) -> str | None:
        if v is not None and v not in ("light", "dark", "system"):
            raise ValueError("Theme must be one of: light, dark, system")
        return v


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    department: str | None = None
    start_date: date | None = None
    theme_preference: str = "system"
    is_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class LoginResponse(BaseModel):
    token: str
    user: UserResponse


class AdminCreateUserRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str = "recruit"
    department: str | None = None
    start_date: date | None = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least 1 uppercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least 1 digit")
        return v

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if len(v) < 2 or len(v) > 100:
            raise ValueError("Name must be between 2 and 100 characters")
        return v

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        if v not in ("recruit", "manager", "admin"):
            raise ValueError("Role must be one of: recruit, manager, admin")
        return v


class AdminUpdateUserRequest(BaseModel):
    name: str | None = None
    role: str | None = None
    department: str | None = None
    start_date: date | None = None
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str | None) -> str | None:
        if v is not None and (len(v) < 2 or len(v) > 100):
            raise ValueError("Name must be between 2 and 100 characters")
        return v

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str | None) -> str | None:
        if v is not None and v not in ("recruit", "manager", "admin"):
            raise ValueError("Role must be one of: recruit, manager, admin")
        return v


class ValidateUserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    is_active: bool

    model_config = {"from_attributes": True}
