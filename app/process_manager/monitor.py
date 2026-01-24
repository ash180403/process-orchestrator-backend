import time
from datetime import datetime
from multiprocessing import Process
from sqlalchemy.orm import Session

from ..db import SessionLocal
from ..models.process import Process as ProcessModel
from ..settings import POLL_INTERVAL_SECONDS, MAX_ERROR_RETRIES
from .worker import worker_main
from .registry import process_registry
from ..utils.logger import log_process_event


def start_worker(process_id):
    p = Process(target=worker_main, args=(process_id,), daemon=True)
    p.start()
    process_registry[str(process_id)] = p

    db = SessionLocal()
    try:
        log_process_event(
            db,
            process_id,
            "INFO",
            "spawned",
            "Worker spawned by monitor",
        )
        db.commit()
    finally:
        db.close()


def recover_running_processes():
    db: Session = SessionLocal()

    try:
        processes = db.query(ProcessModel).all()

        for proc in processes:
            if proc.status == "running":
                if proc.autorun:
                    start_worker(proc.id)
                else:
                    proc.status = "stopped"

        db.commit()
    finally:
        db.close()


def monitor_loop():
    # recovery on backend startup
    recover_running_processes()

def monitor_loop():
    while True:
        db = SessionLocal()
        try:
            processes = db.query(Process).filter(Process.status == "running").all()

            for p in processes:
                p.pnl_abs += 1
                p.pnl_pct += 1
                p.pnl_min_abs = min(p.pnl_min_abs, p.pnl_abs)
                p.pnl_max_abs = max(p.pnl_max_abs, p.pnl_abs)

                if p.pnl_abs >= p.target:
                    p.status = "completed"

            db.commit()
        finally:
            db.close()

        time.sleep(2)