import os
from typing import Optional

class Config:
    REDIS_HOST: str = os.getenv("REDIS_HOST","localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    REDIS_QUEUE_NAME: str = os.getenv("REDIS_QUEUE_NAME", "task_queue")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://myuser:password@localhost:5432/task_queue_db")
    
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    JOB_TIMEOUT: int = int(os.getenv("JOB_TIMEOUT", "300"))

    RETRY_DELAY: float = float(os.getenv("RETRY_DELAY", "1.0"))
    RETRY_MAX_DELAY: float = float(os.getenv("RETRY_MAX_DELAY", "60.0"))
    RETRY_EXPONENTIAL_BACKOFF: bool = os.getenv("RETRY_EXPONENTIAL_BACKOFF", "true").lower() == "true"

config = Config()
