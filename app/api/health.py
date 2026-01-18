from fastapi import APIRouter
from sqlalchemy.orm import Session

from ..db import SessionLocal
from ..models.process import Process
from ..process_manager.registry import process_registry

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    db: Session = SessionLocal()

    try:
        total = db.query(Process).count()
        running = db.query(Process).filter(Process.status == "running").count()
        failed = db.query(Process).filter(Process.status == "failed").count()

        alive_workers = sum(
            1 for p in process_registry.values() if p.is_alive()
        )

        return {
            "status": "ok",
            "total_processes": total,
            "running_processes": running,
            "failed_processes": failed,
            "workers_alive": alive_workers,
        }

    finally:
        db.close()
