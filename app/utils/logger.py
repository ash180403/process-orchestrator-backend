from sqlalchemy.orm import Session
from uuid import UUID

from ..models.process_log import ProcessLog


def log_process_event(
    db: Session,
    process_id: UUID,
    level: str,
    event: str,
    message: str,
):
    log = ProcessLog(
        process_id=process_id,
        level=level,
        event=event,
        message=message,
    )
    db.add(log)
