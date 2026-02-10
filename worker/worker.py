import signal
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import time
import logging
import json
import uuid
from datetime import datetime
from typing import Optional
from worker.executer import JobExecuter
from worker.retry import RetryJob
from task_queue.redis_queue import RedisQueue
from db.database import SessionLocal
from db.crud import get_job, update_job_status
from api.config import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

logger = logging.getLogger(__name__)

# Create the worker class
class Worker:
    
    # Worker constructor that gives the worker a unique id and connects to the redis queue.
    def __init__(self, worker_id: Optional[str] = None, pull_interval: int = 1, timeout: int = 300):
        self.worker_id = worker_id or f"worker-{uuid.uuid4().hex[:8]}"
        self.pull_interval = pull_interval
        self.running = False
        self.redis_queue = RedisQueue(host=config.REDIS_HOST, port=config.REDIS_PORT, db=config.REDIS_DB, queue_name=config.REDIS_QUEUE_NAME)
        self.executer = JobExecuter(timeout=timeout)
        self.retry_job = RetryJob(delay=config.RETRY_DELAY, max_delay=config.RETRY_MAX_DELAY, exp_backoff=config.RETRY_EXPONENTIAL_BACKOFF)
        signal.signal(signal.SIGTERM, self.shutdown_handler)
        signal.signal(signal.SIGINT, self.shutdown_handler)

        logger.info(f"Worker {self.worker_id} initialized")
    
    # Function to handle shotdown properly
    def shutdown_handler(self, signum, frame):
        logger.info(f"Worker {self.worker_id} recieved shutdown signal")
        self.running = False

    # Function to process a job after recieving one from redis queue
    def process_job(self, job_id: str):
        logger.info(f"Worker {self.worker_id} processing job {job_id}")

        db = SessionLocal()
        
        # Gets all of the job data
        job = get_job(db, job_id)
        command = job.command if job else None
        try:
            # Update the job's status to running 
            update_job_status(db, job_id, status="running", worker_id=self.worker_id, started_at=datetime.utcnow())
            
            # Executes the command using executer.py
            result = self.executer.execute(command)

            # Checks for success of the executer
            # Will update the job's status to completed and acknowloedge the job in the redis queue
            if result["success"]:
                logger.info(f"Job {job_id} completed successfully")
                update_job_status(db, job_id, status="completed", result=result["stdout"], finished_at=datetime.utcnow())
                self.redis_queue.acknowledge_job(job_id)
            
            # If the job failed to run then it will handle the retry attempt
            else:
                current_retries = job.retries if job else 0
                max_retries = job.max_retries if job else 3
                
                # reset the job's status to pending if there are still retry attempts left and requeue it in the redis queue
                if self.retry_job.check_retries(current_retries, max_retries):
                    logger.warning(f"Job {job_id} failed, requeuing {current_retries + 1}/{max_retries}")
                    update_job_status(db, job_id, status="pending", retries=current_retries+1)
                    self.retry_job.wait_before_retry(current_retries)
                    self.redis_queue.requeue_job(job_id)

                # If no more retry attempts left then update the job's status to failed and remove it from redis queue
                else:
                    logger.error(f"Job {job_id} failed, no more retries")
                    update_job_status(
                            db, 
                            job_id, 
                            status="failed", 
                            error=result.get("stderr") or result.get("error", "Unknown Error"), 
                            finished_at=datetime.utcnow()
                        )
                    self.redis_queue.acknowledge_job(job_id)

        except Exception as e:
            logger.error(f"Error processing job {job_id}: {str(e)}")

            try:
                update_job_status(db, job_id, status="failed", error=str(e), finished_at=datetime.utcnow())
                self.redis_queue.acknowledge_job(job_id)
            except Exception as update_error:
                logger.error(f"Error updating the job {job_id} status: {str(update_error)}")
        finally: 
            db.close()
    
    # Main loop of the worker
    def run(self):
        self.running = True
        logger.info(f"Worker {self.worker_id} starting main loop")

        while self.running:
            try:
                job_id = self.redis_queue.pull_job(timeout=self.pull_interval)
                
                if job_id:
                    self.process_job(job_id)
                else:
                    logger.debug(f"No jobs available, waiting {self.pull_interval}")
                    time.sleep(self.pull_interval)

            except Exception as e:
                logger.error(f"Error in worker loop: {str(e)}")
                time.sleep(self.pull_interval)

        logger.info(f"Worker {self.worker_id} shutting down")

# Initalizes the worker and begins its main loop
def main():
    worker = Worker()
    worker.run()

if __name__ == "__main__":
    main()




