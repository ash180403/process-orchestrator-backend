from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from typing import Literal
from uuid import UUID

ProcessStatus = Literal["running", "stopped", "failed", "completed"]


class ProcessBase(BaseModel):
    sl: float
    target: float
    autorun: bool


class ProcessCreate(ProcessBase):
    pass


class ProcessResponse(ProcessBase):
    id: UUID
    status: ProcessStatus

    pnl_abs: float
    pnl_pct: float
    pnl_min_abs: float
    pnl_min_pct: float
    pnl_max_abs: float
    pnl_max_pct: float

    next_retry_at: Optional[datetime]

    class Config:
        from_attributes = True

class ProcessLogResponse(BaseModel):
    id: UUID
    process_id: UUID
    level: str
    event: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True