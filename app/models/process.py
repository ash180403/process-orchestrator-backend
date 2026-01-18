import uuid
from sqlalchemy import Column, String, Boolean, Numeric, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from ..db import Base


class Process(Base):
    __tablename__ = "processes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    sl = Column(Numeric, nullable=False)
    target = Column(Numeric, nullable=False)
    autorun = Column(Boolean, default=False)

    status = Column(String, nullable=False)

    pnl_abs = Column(Numeric, default=0)
    pnl_pct = Column(Numeric, default=0)

    pnl_min_abs = Column(Numeric, default=0)
    pnl_min_pct = Column(Numeric, default=0)

    pnl_max_abs = Column(Numeric, default=0)
    pnl_max_pct = Column(Numeric, default=0)

    last_error = Column(String)
    same_error_count = Column(Integer, default=0)

    next_retry_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
