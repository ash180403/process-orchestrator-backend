import os
from datetime import timedelta


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:admin@localhost:5432/process_orchestrator"
)

POLL_INTERVAL_SECONDS = 3
MAX_ERROR_RETRIES = 5

BASE_RESTART_DELAY_SECONDS = 2
MAX_RESTART_DELAY_SECONDS = 60