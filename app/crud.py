from sqlalchemy.orm import Session
from .models.process import Process
from . import schemas
from .models.process_log import ProcessLog
from uuid import UUID

def get_processes(db: Session):
    return db.query(Process).all()

def delete_all_processes(db: Session):
    db.query(Process).delete()
    db.commit()


def create_process(db: Session, process: schemas.ProcessCreate):
    db_process = Process(
        sl=process.sl,
        target=process.target,
        autorun=process.autorun,
        status="stopped",
    )
    db.add(db_process)
    db.commit()
    db.refresh(db_process)
    return db_process


ALLOWED_TRANSITIONS = {
    "stopped": {"running"},
    "running": {"stopped", "completed", "failed"},
    "failed": {"stopped"},
    "completed": set(),
}

def get_process_logs(db: Session, process_id):
    return (
        db.query(ProcessLog)
        .filter(ProcessLog.process_id == process_id)
        .order_by(ProcessLog.created_at.asc())
        .all()
    )

def update_process_status(db, process_id, new_status: str):
    proc = db.query(Process).get(process_id)
    if not proc:
        return None

    current = proc.status

    if new_status not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValueError(f"Invalid state transition: {current} → {new_status}")

    proc.status = new_status
    db.commit()
    return proc

def reset_process(db: Session, process_id):
    proc = db.query(Process).get(process_id)
    if not proc:
        return None

    if proc.status == "running":
        raise ValueError("Cannot reset a running process")

    proc.status = "stopped"

    proc.pnl_abs = 0
    proc.pnl_pct = 0
    proc.pnl_min_abs = 0
    proc.pnl_min_pct = 0
    proc.pnl_max_abs = 0
    proc.pnl_max_pct = 0

    proc.last_error = None
    proc.same_error_count = 0
    proc.next_retry_at = None

    db.commit()
    return proc

def delete_process(db: Session, process_id: UUID):
    process = (
        db.query(Process)
        .filter(Process.id == process_id)
        .first()
    )

    if not process:
        raise ValueError("Process not found")

    db.delete(process)
    db.commit()
