from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from datetime import datetime
from db.database import Base

# The model of the database. Defines all of the columns for each new job
class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String, unique=True, index=True)
    worker_id = Column(String, default=None)
    status = Column(String, default="pending")
    command = Column(String, nullable=False)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, default=None)
    finished_at = Column(DateTime, default=None)
    retries = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    result = Column(Text, default=None)
    error = Column(Text, default=None)
