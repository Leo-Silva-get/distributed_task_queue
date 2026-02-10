import sys
from pathlib import Path

# Setting Project root directory
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI
from api.routes import router, set_redis_queue
from db.database import Base, engine
from api.config import config
from task_queue.redis_queue import RedisQueue
from contextlib import asynccontextmanager
from common.logging import logging_setup
import logging

logging_setup()
logger = logging.getLogger(__name__)
redis_queue = None

# Api lifespand loop
@asynccontextmanager
async def lifespan(app: FastAPI):
    global redis_queue
    
    # Initializing the Redis Queue
    try:
        redis_queue = RedisQueue(
                host=config.REDIS_HOST,
                port=config.REDIS_PORT,
                db=config.REDIS_DB,
                queue_name=config.REDIS_QUEUE_NAME
            )
        set_redis_queue(redis_queue)
        logger.info("Redis Queue initialized Successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Redis Queue: {e}")
    
    # Opening the Database
    Base.metadata.create_all(bind=engine)
    
    yield

    if redis_queue:
        redis_queue.close()
        logger.info("Redis Queue closed")

# Creating the app
app = FastAPI(
        title="Distributed Task Execution System", 
        description="REST API for submitting and tracking computational jobs",
        version="1.0.0",
        lifespan=lifespan
    )

# Setting api router as the api.router.py file
app.include_router(router)

# Setting the api directories
@app.get("/")
def root():
    return {
            "message": "Distributed Task Executuion System API",
            "docs": "/docs",
            "health": "/health"
            }
