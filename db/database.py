from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Accessing-creating the database
DATABASE_URL = "postgresql://myuser:password@localhost:5432/task_queue_db"
engine = create_engine(DATABASE_URL, echo=True)

Base = declarative_base()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Function to get the database in other files
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
