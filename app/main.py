from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from multiprocessing import Process

from .db import Base, engine
from .api import processes
from .api import health
from .process_manager.monitor import monitor_loop

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Process Orchestrator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(processes.router)
app.include_router(health.router)

def start_monitor_process():
    p = Process(target=monitor_loop)
    p.start()


@app.on_event("startup")
def start_monitor():
    t = threading.Thread(target=monitor_loop, daemon=True)
    t.start()
