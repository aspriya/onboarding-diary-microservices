"""SQLAlchemy models for admin service.

TODO: The admin service currently shares the auth_db directly for simplicity.
This can be refactored to use HTTP calls to the auth service later.
"""

from uuid import uuid4

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    String,
    func,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    email = Column(String, unique=True, nullable=False, index=True)
    password = Column(String, nullable=False)
    name = Column(String(100), nullable=False)
    role = Column(
        Enum("recruit", "manager", "admin", name="role_enum"),
        default="recruit",
    )
    department = Column(String, nullable=True)
    start_date = Column(Date, nullable=True)
    manager_id = Column(String, ForeignKey("users.id"), nullable=True)
    theme_preference = Column(
        Enum("light", "dark", "system", name="theme_enum"),
        default="system",
    )
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    manager = relationship("User", remote_side=[id], foreign_keys=[manager_id])
