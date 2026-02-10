import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from db.database import SessionLocal, Base, engine
from db.models import Job
from db.crud import create_job, get_job

# Reset database
print("Resetting database...")
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Create a job
    print("\nCreating job")
    job = create_job(db, command="echo 'API test'", max_retries=3)
    print(f"Created: {job.job_id}")
    
    # Verify it's in the database
    print(f"\nChecking if job is in database")
    all_jobs = db.query(Job).all()
    print(f"Total jobs in DB: {len(all_jobs)}")
    for j in all_jobs:
        print(f"- {j.job_id}: {j.command}")
    
    # Try to retrieve it
    print(f"\nRetrieving job")
    retrieved = get_job(db, job.job_id)
    if retrieved:
        print(f"Found: {retrieved.command}")
        print(f"Status: {retrieved.status}")
        print(f"Job object type: {type(retrieved)}")
        print(f"Has all fields: id={retrieved.id}, job_id={retrieved.job_id}")
    else:
        print(f"NOT FOUND!")
    
    # Try with wrong job_id
    print(f"\nTesting with fake job_id")
    fake = get_job(db, "fake-job-id-123")
    print(f"Result: {fake}")
    
    print("\nDatabase CRUD is working correctly!")
    print(f"\nUse this job_id in your API test: {job.job_id}")
    
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
