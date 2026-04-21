import enum
from uuid import uuid4

from sqlalchemy import Boolean, Column, Date, DateTime, Enum as SAEnum, String, Text
from sqlalchemy.sql import func

from shared.database import Base


class IssueSeverity(str, enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class IssueStatus(str, enum.Enum):
    OPEN = "Open"
    IN_PROGRESS = "InProgress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


class IssueEntry(Base):
    __tablename__ = "issue_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(
        SAEnum("Low", "Medium", "High", "Critical", name="issue_severity"),
        nullable=False,
    )
    status = Column(
        SAEnum("Open", "InProgress", "Resolved", "Closed", name="issue_status"),
        default="Open",
    )
    resolution_notes = Column(Text, nullable=True)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
