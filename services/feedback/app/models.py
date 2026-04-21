"""SQLAlchemy ORM models for the Feedback service."""

from uuid import uuid4

from sqlalchemy import Boolean, Column, Date, DateTime, Enum as SAEnum, String, Text, func

from shared.database import Base


class FeedbackEntry(Base):
    """Feedback entry model."""

    __tablename__ = "feedback_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    subject = Column(String(200), nullable=False)
    type = Column(
        SAEnum("Positive", "Suggestion", "Concern", name="feedback_type"),
        nullable=False,
    )
    details = Column(Text, nullable=False)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
