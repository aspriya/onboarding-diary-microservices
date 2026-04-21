from uuid import uuid4

from sqlalchemy import Boolean, Column, Date, DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY

from shared.database import Base


class NoteEntry(Base):
    __tablename__ = "note_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    user_id = Column(String, nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=True)
    tags = Column(ARRAY(String), default=list)
    is_deleted = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
