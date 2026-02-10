from sqlalchemy.orm import Session
from db.models import Job
from datetime import datetime
import uuid

# Function for creating jobs to be used by the api
def create_job(db: Session, command: str, max_retries: int = 3):
    
    job = Job(
            job_id=str(uuid.uuid4()),
            command=command,
            max_retries=max_retries,
            status="pending"
            )
    db.add(job)
    db.commit()
    db.refresh(job)

    return job

# Function for getting jobs to be used by the api
def get_job(db: Session, job_id: str):
    return db.query(Job).filter(Job.job_id == job_id).first()

# Function for updating information in the database to be used by the workers
def update_job_status(db: Session, job_id: str, status: str, **kwargs):
    job = get_job(db, job_id)
    if job:
        job.status = status
        for key, value in kwargs.items():
            setattr(job, key, value)
        db.commit()
        db.refresh(job)
        return job
    return None
