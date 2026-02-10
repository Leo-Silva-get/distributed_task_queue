import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from db.database import Base, engine, SessionLocal
from db.models import Job
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Drops all of the existing tables
def drop_tables():
    try:
        logger.info("Dropping existing tables")
        Base.metadata.drop_all(bind=engine)
        logger.info("Tables dropped successfully")
    except Exception as e:
        logger.error(f"Error dropping tables: {e}")
        raise

# Creates new tables
def create_tables():
    try:
        logger.info("Creating tables")
        Base.metadata.create_all(bind=engine)
        logger.info("Tables created successfully")
    except Exception as e:
        logger.error(f"Error creating tables: {e}")
        raise

# Checks that tables are created
def verify_tables(): 
    try:
        db = SessionLocal()
        result = db.execute("SELECT COUNT(*) FROM jobs")
        count = result.scalar()
        logger.info(f"Jobs table exists with {count} rows")
        db.close()
    except Exception as e:
        logger.error(f"Verification failed: {e}")
        raise

# Runs each function in the proper order
def main(): 
    logger.info("Database Reinitialization")
    
    try:
        drop_tables()

        create_tables()
        
        verify_tables()
        
        logger.info("\n\nDatabase reinitialization completed successfully!\n\n")
        
    except Exception as e:
        logger.error(f"Database reinitialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
