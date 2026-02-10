import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from db.models import Job
from db.database import engine, SessionLocal, Base
from db.crud import create_job, get_job, update_job_status

# Function to reset the tables in teh database
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

# Function to test the database
def test_database():
    print("Testing Database connection")
    reset_database()
    db = SessionLocal()
    
    try:
        # Test the creation of a job
        print("Creating jobs")
        job = create_job(db, command="echo 'Hello World'", max_retries=3)
        print(f"Job created with ID: {job.job_id}")
        print(f"Status: {job.status}")
        print(f"Command: {job.command}")

        # Test the get request of a job
        print("Retrieving Jobs")
        retrieved = get_job(db, job.job_id)
        print(f"Command: {retrieved.command}")
        
        # Test updating a job's status
        print("Updating job status")
        updated = update_job_status(db, job.job_id, "running")
        print(f"\n\nUpdated Status: {job.status}\n\n")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    test_database()
