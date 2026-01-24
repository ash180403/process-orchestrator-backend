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

    while True:
        db: Session = SessionLocal()

        try:
            processes = db.query(ProcessModel).all()

            for proc in processes:
                pid = str(proc.id)
                worker = process_registry.get(pid)
                is_alive = worker.is_alive() if worker else False

                # restart logic
                if proc.status == "running" and not is_alive:
                    if proc.same_error_count >= MAX_ERROR_RETRIES:
                        proc.status = "failed"

                        log_process_event(
                            db,
                            proc.id,
                            "ERROR",
                            "failed",
                            "Max retry limit reached",
                        )

                        process_registry.pop(pid, None)
                        continue

                    if proc.autorun:
                        if proc.next_retry_at and datetime.utcnow() < proc.next_retry_at:
                            continue
                        start_worker(proc.id)

                # cleanup logic
                if proc.status in ("stopped", "completed", "failed") and is_alive:
                    worker.terminate()
                    process_registry.pop(pid, None)

            db.commit()
        finally:
            db.close()

        time.sleep(POLL_INTERVAL_SECONDS)
