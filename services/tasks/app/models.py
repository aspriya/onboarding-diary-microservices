from sqlalchemy import Column, String, Date, Text, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.sql import func
from uuid import uuid4

from shared.database import Base


class TaskEntry(Base):
    __tablename__ = "task_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(
        SAEnum(
            "Learning", "Setup", "Meeting", "Documentation", "Development", "Other",
            name="task_category",
        ),
        nullable=False,
    )
    status = Column(
        SAEnum(
            "NotStarted", "InProgress", "Completed", "Blocked",
            name="task_status",
        ),
        default="NotStarted",
    )
    priority = Column(
        SAEnum("Low", "Medium", "High", "Critical", name="priority_enum"),
        default="Medium",
    )
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
