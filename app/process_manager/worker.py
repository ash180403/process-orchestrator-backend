import time
import traceback
from datetime import datetime, timedelta
from uuid import UUID
from sqlalchemy.orm import Session

from ..db import SessionLocal
from ..models.process import Process as ProcessModel
from ..settings import (
    BASE_RESTART_DELAY_SECONDS,
    MAX_RESTART_DELAY_SECONDS,
)
from ..utils.logger import log_process_event


def worker_main(process_id: UUID):
    db: Session = SessionLocal()

    try:
        proc = db.query(ProcessModel).get(process_id)
        if not proc:
            return

        log_process_event(
            db,
            proc.id,
            "INFO",
            "started",
            "Worker started",
        )
        db.commit()

        pnl = float(proc.pnl_abs)

        while True:
            time.sleep(1)

            db.refresh(proc)

            # graceful stop
            if proc.status != "running":
                return

            pnl += float(proc.sl)

            pct = (pnl / float(proc.target)) * 100 if proc.target != 0 else 0

            proc.pnl_abs = pnl
            proc.pnl_pct = pct

            proc.pnl_min_abs = min(proc.pnl_min_abs, pnl)
            proc.pnl_min_pct = min(proc.pnl_min_pct, pct)

            proc.pnl_max_abs = max(proc.pnl_max_abs, pnl)
            proc.pnl_max_pct = max(proc.pnl_max_pct, pct)

            # completion
            if pnl >= float(proc.target) and proc.status == "running":
                proc.status = "completed"
                proc.same_error_count = 0
                proc.last_error = None
                proc.next_retry_at = None

                log_process_event(
                    db,
                    proc.id,
                    "INFO",
                    "completed",
                    f"Process completed at PnL={pnl}",
                )

                db.commit()
                return

            db.commit()

    except Exception:
        error = traceback.format_exc()
        proc = db.query(ProcessModel).get(process_id)

        if proc:
            if proc.last_error == error:
                proc.same_error_count += 1
            else:
                proc.same_error_count = 1

            delay = min(
                BASE_RESTART_DELAY_SECONDS * (2 ** proc.same_error_count),
                MAX_RESTART_DELAY_SECONDS,
            )

            proc.last_error = error
            proc.next_retry_at = datetime.utcnow() + timedelta(seconds=delay)

            log_process_event(
                db,
                proc.id,
                "ERROR",
                "crashed",
                error.splitlines()[-1],
            )

            log_process_event(
                db,
                proc.id,
                "INFO",
                "retry_scheduled",
                f"Restart scheduled at {proc.next_retry_at}",
            )

            db.commit()

    finally:
        db.close()
