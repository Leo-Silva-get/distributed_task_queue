from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from db.database import get_db
from db.crud import create_job, get_job
from api.schemas import JobSubmitRequest, JobResponse, JobSubmitResponse, HealthResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

redisqueue = None

# Function for setting the redis queue in api.main.py
def set_redis_queue(queue):
    global redisqueue
    redisqueue = queue

# Ensures there is a redis queue then returns it
def get_redis_queue():
    if redisqueue is None:
        raise HTTPException(status_code=503, detail="Redis Queue was not initialized")
    return redisqueue

# Router for submitting a job
@router.post("/jobs", response_model=JobSubmitResponse)
def submit_job(job_request: JobSubmitRequest, db: Session = Depends(get_db)):
    try:
        # Sends the job to the database
        job = create_job(db, command=job_request.command, max_retries=job_request.max_retries)

        # Pushes the job to the redis queue
        redis_queue = get_redis_queue()
        success = redis_queue.push_job(job.job_id)
        
        # Ensures job was pushed succesfully
        if not success:
            logger.error(f"Failed to push job {job.job_id} to redis queue")
            raise HTTPException(status_code=500, detail="Failed to push job to redis queue")

        logger.info(f"Pushed job {job.job_id} to redis queue")

        return JobSubmitResponse(job_id=job.job_id, status=job.status, message="Job Submitted Successfully")

    except Exception as e:

        logger.error(f"Error submitting job: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to submit job: {str(e)}")

# Router for getting a job
@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job_status(job_id: str, db: Session = Depends(get_db)):
    try:
        # Gets the job from the database
        job = get_job(db, job_id)
        
        # Checks if get request was successful
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

        return job
    except Exception as e:
        logger.error(f"Error fetching job: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch job: {str(e)}")

# Router for health check
@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    # Checks if database is healthy
    try:
        db.execute(text("Select 1"))
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"
    
    # Checks if redis queue is healthy
    try:
        redis_queue = get_redis_queue()
        redis_health = redis_queue.health_check()
        redis_status = "healthy" if redis_health else "unhealthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        redis_status = "unhealthy"

    overall_health = "healthy" if db_status == "healthy" and redis_status == "healthy" else "unhealthy"

    return HealthResponse(status=overall_health, database=db_status, redis=redis_status)


