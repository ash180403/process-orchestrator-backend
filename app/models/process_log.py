import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from ..db import Base


class ProcessLog(Base):
    __tablename__ = "process_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    process_id = Column(
        UUID(as_uuid=True),
        ForeignKey("processes.id", ondelete="CASCADE"),
        nullable=False,
    )

    level = Column(String, nullable=False)
    event = Column(String, nullable=False)
    message = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
