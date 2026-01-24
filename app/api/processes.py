from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from ..db import get_db
from .. import crud, schemas

router = APIRouter(prefix="/processes", tags=["processes"])


@router.get("/", response_model=list[schemas.ProcessResponse])
def list_processes(db: Session = Depends(get_db)):
    return crud.get_processes(db)

@router.get("/{process_id}/logs", response_model=list[schemas.ProcessLogResponse])
def get_logs(process_id: UUID, db: Session = Depends(get_db)):
    logs = crud.get_process_logs(db, process_id)
    return logs


@router.post("/", response_model=schemas.ProcessResponse)
def create_process(
    process: schemas.ProcessCreate,
    db: Session = Depends(get_db),
):
    return crud.create_process(db, process)


@router.post("/{process_id}/start")
def start_process(process_id: UUID, db: Session = Depends(get_db)):
    try:
        crud.update_process_status(db, process_id, "running")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"status": "started"}


@router.post("/{process_id}/stop")
def stop_process(process_id: UUID, db: Session = Depends(get_db)):
    try:
        crud.update_process_status(db, process_id, "stopped")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {"status": "stopped"}
@router.post("/{process_id}/reset", response_model=schemas.ProcessResponse)
def reset_process(
    process_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        proc = crud.reset_process(db, process_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not proc:
        raise HTTPException(status_code=404, detail="Process not found")

    return proc

@router.delete("/")
def delete_all_processes(db: Session = Depends(get_db)):
    crud.delete_all_processes(db)
    return {"status": "all processes deleted"}
@router.delete("/{process_id}")
def delete_process(
    process_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        crud.delete_process(db, process_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return {"status": "process deleted"}
