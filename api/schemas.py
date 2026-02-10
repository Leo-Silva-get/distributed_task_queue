from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# Model for submitting jobs
class JobSubmitRequest(BaseModel):
    command: str
    max_retries: Optional[int] = 3 

# Model for response of requesting a job's data
class JobResponse(BaseModel):
    job_id: str
    command: str
    status: str
    submitted_at: datetime
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    retries: int
    max_retries: int
    worker_id: Optional[str] = None
    result: Optional[str] = None
    error: Optional[str] = None

    class Config:
        from_attributes = True

# Model for response after submitting a job
class JobSubmitResponse(BaseModel):
    job_id: str
    status: str
    message: str

# Model for response after a health check
class HealthResponse(BaseModel):
    status: str
    database: str
    redis: str
