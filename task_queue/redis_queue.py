import redis
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Creating the Redis Queue class
class RedisQueue:

    # Defining the class constructor
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0, queue_name: str = "task_queue"):
        
        self.host = host
        self.port = port
        self.db = db
        self.queue_name = queue_name
        self.processing_queue = f"{queue_name}:processing"
        
        # Using the constructor variables to connect to redis database
        try:
            self.client = redis.Redis(
                    host=host,
                    port=port,
                    db=db,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5
                )

            self.client.ping()
            logger.info(f"Connected to Redis at {host}:{port}")
        except redis.ConnectionError as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    # Defining the fuction for api/workers to push to redis queue
    def push_job(self, job_id: str) -> bool:
        
        try:
            self.client.rpush(self.queue_name, job_id)
            logger.info(f"Job {job_id} has been added to queue")
            return True
        except redis.RedisError as e:
            logger.error(f"Failed to push job {job_id}: {e}")
            return False

    # Defining the function for workers to pull from the redis queue
    def pull_job(self, timeout: int = 5) -> Optional[str]:
        
        try:
            result = self.client.blpop(self.queue_name, timeout=timeout)
            
            # After removing the job form the main queue push it to the processing queue while job is being processed
            if result:
                queue_name, job_id = result
                logger.info(f"Job {job_id} pulled from queue")
                self.client.rpush(self.processing_queue, job_id)

                return job_id
            return None
        except redis.RedisError as e:
            logger.error(f"Failed to pull job: {e}")
            return None

    # Defining a function for workers to remove a completed job from the queue
    def acknowledge_job(self, job_id: str) -> bool:

        try:
            # Removes job from the processing queue
            removed = self.client.lrem(self.processing_queue, 1, job_id)
            if removed:
                logger.info(f"Job {job_id} acknowledged and removed from processing queue")
                return True
            else:
                logger.warning(f"Job {job_id} not found in processing queue")
                return False
        except redis.RedisError as e:
            logger.error(f"Failed to acknowledge job {job_id}: {e}")
            return False

    # Defines a function for workers to requeue a job upon failure.
    def requeue_job(self, job_id: str) -> bool:

        try:
            # Removes the job from the processing queue and re queues it in the main queue.
            self.client.lrem(self.processing_queue, 1, job_id)
            self.client.rpush(self.queue_name, job_id)
            logger.info(f"Job {job_id} requeued for retry")
            return True
        except redis.RedisError as e:
            logger.error(f"Failed to requeue job {job_id}: {e}")
            return False

    # Returns the length of the queue used for testing
    def get_queue_length(self) -> int:
        try:
            return self.client.llen(self.queue_name)
        except redis.RedisError as e:
            logger.error(f"Failed to get queue length: {e}")
            return 0
    # Returns the length of the processing queue used for testing
    def get_processing_length(self) -> int:
        try:
            return self.client.llen(self.processing_queue)
        except redis.RedisError as e:
            logger.error(f"Failed to get the processing queue length: {e}")
            return 0

    # Function to check the health of the redis queue.
    def health_check(self) -> bool:
        try:
            return self.client.ping()
        except redis.RedisError:
            return False

    # Function that returns all useful information from the redis queue
    def get_stats(self) -> dict:

        try:
            return {
                    "pending_jobs": self.get_queue_length(),
                    "processing_jobs": self.get_processing_length(),
                    "connected": self.health_check()
                }
        except Exception as e:
            logger.error(f"Failed to get redis stats: {e}")
            return {"pending_jobs":0, "processing_jobs": 0, "connected": False}

    # Function to clear the queue after tests or shutdown.
    def clear_queue(self) -> bool:

        try:
            self.client.delete(self.queue_name)
            self.client.delete(self.processing_queue)
            logger.info("Queue Cleared")
            return True
        except redis.RedisError as e:
            logger.error(f"Failed to clear queue: {e}")
            return False
    
    # Function to close the queue for test or shutdown.
    def close(self):

        try:
            self.client.close()
            logger.info("Redis Closed")

        except Exception as e:
            logger.error(f"Failed to close redis: {e}")

# vim: set filetype=python ts=4 sw=4 et :


