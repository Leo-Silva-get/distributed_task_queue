# Distributed Task Execution System

A distributed task execution system built with Python, FastAPI, Redis, and PostgreSQL. This system demonstrates scalable asynchronous job processing with fault tolerance, retry mechanisms, and persistent storage.

## Project Overview

This project showcases enterprise-level backend development skills including:
- REST API design with FastAPI
- Distributed systems architecture
- Asynchronous task processing
- Database design and ORM usage
- Fault-tolerant system design

## Key Features

- **REST API** - Submit and track computational jobs via HTTP endpoints
- **Redis Queue** - Efficient task queuing with FIFO processing
- **Parallel Workers** - Multiple workers process jobs concurrently
- **Persistent Storage** - Job metadata and results stored in PostgreSQL
- **Retry Logic** - Automatic retry with exponential backoff for failed jobs
- **Health Checks** - Monitor system component health
- **Graceful Shutdown** - Workers handle termination signals properly

## Architecture

```
Client → FastAPI Server → Database → Redis Queue → Worker Pool → Database
```

### Components

1. **API Server (FastAPI)** - Handles job submission and status queries
2. **Redis Queue** - Decouples job submission from execution
3. **Worker Pool** - Multiple processes execute jobs in parallel
4. **PostgreSQL Database** - Stores job metadata, results, and error logs

## Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Redis 6+
- pip and virtualenv


### Prerequisites Installation

For this project please use Linux/WSL.

#### Python 3.8+
```bash
# Update package list
sudo apt update

# Install Python 3 and pip
sudo apt install -y python3 python3-pip python3-venv

# Verify installation
python3 --version
pip3 --version
```

#### PostgreSQL 12+
```bash
# Install PostgreSQL
sudo apt install -y postgresql postgresql-contrib

# Start PostgreSQL service
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Switch to postgres user
sudo -u postgres psql

# In PostgreSQL prompt, create database and user:
CREATE USER myuser WITH PASSWORD 'password';
CREATE DATABASE task_queue_db OWNER myuser;
GRANT ALL PRIVILEGES ON DATABASE task_queue_db TO myuser;
\q
```
   
#### Redis 6+
```bash
# Install Redis
sudo apt install -y redis-server

# Start Redis service
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Test Redis
redis-cli ping
# Should return: PONG
```
      
### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Leo-Silva-get/distributed-task-queue.git
cd distributed-task-queue
```

2. **Create and activate virtual environment**
```bash
python -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your database and Redis credentials if you changed them
```

5. **Start PostgreSQL**
```bash
sudo systemctl start postgresql
```

6. **Start Redis**
```bash
redis-server
```

7. **Initialize the database**
```bash
cd db
python3 init_db.py
cd ..
```

8. **Start the API server**
```bash
cd api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

9. **Start workers** (in separate terminals)
```bash
# Terminal 1
python3 worker/worker.py

# Terminal 2
python3 worker/worker.py

# Terminal 3
python3 worker/worker.py
```

## Usage

### Submit a Job

```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "command": "echo Hello World",
    "max_retries": 3
  }'
```

Response:
```json
{
  # This is an example job_id you will get yours from the response.
  "job_id": "550e8400-e29b-41d4-a716-446655440000", 
  "status": "pending",
  "message": "Job Submitted Successfully"
}
```

### Check Job Status

```bash
curl http://localhost:8000/jobs/550e8400-e29b-41d4-a716-446655440000
```

Response:
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "command": "echo Hello World",
  "status": "completed",
  "submitted_at": "2024-02-09T10:30:00",
  "started_at": "2024-02-09T10:30:05",
  "finished_at": "2024-02-09T10:30:06",
  "retries": 0,
  "max_retries": 3,
  "worker_id": "worker-abc123",
  "result": "Hello World\n",
  "error": null
}
```

### Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "database": "healthy",
  "redis": "healthy"
}
```

## Project Structure

```
distributed-task-queue/
│
├── api/
│   ├── main.py              # FastAPI application entry point
│   ├── routes.py            # API endpoints
│   ├── schemas.py           # Pydantic models
│   └── config.py            # Configuration management
│
├── worker/
│   ├── worker.py            # Worker main loop
│   ├── executer.py          # Job execution logic
│   └── retry.py             # Retry mechanism
│
├── queue/
│   └── redis_queue.py       # Redis queue 
│
├── db/
│   ├── database.py          # Database connection
│   ├── init_db.py           # Database initializaiton
│   ├── models.py            # SQLAlchemy models
│   └── crud.py              # Database operations
│
├── common/
│   └── logging.py           # Logging setup
│   
│
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
└── README.md                # This file
```

## Configuration

Environment variables (set in `.env`):

```bash
# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_QUEUE_NAME=task_queue

# Database Configuration
DATABASE_URL=postgresql://myuser:password@localhost:5432/task_queue_db

# Job Configuration
MAX_RETRIES=3
JOB_TIMEOUT=300

# Retry Configuration
RETRY_DELAY=1.0
RETRY_MAX_DELAY=60.0
RETRY_EXPONENTIAL_BACKOFF=true
```

## System Design Decisions

### Why Redis?
- Fast in-memory data store for queue operations
- Built-in list operations (LPUSH/RPOP) perfect for FIFO queues
- Simple acknowledgment pattern with processing queue

### Why PostgreSQL?
- Rich query capabilities for job analytics
- Industry-standard relational database
- Excellent Python ORM support with SQLAlchemy

### Why Separate Workers?
- Horizontal scalability - add workers to increase throughput
- Fault isolation - worker crashes don't affect API
- Parallel processing - multiple jobs execute simultaneously

## Technology Stack

- **Python 3.8+** - Modern, readable, widely-used language
- **FastAPI** - High-performance async web framework
- **Redis** - In-memory data store for task queue
- **PostgreSQL** - Relational database for persistence
- **SQLAlchemy** - Python SQL toolkit and ORM
- **Pydantic** - Data validation using Python type hints
- **Uvicorn** - Lightning-fast ASGI server

## Learning Outcomes

This project demonstrates understanding of:

1. **Distributed Systems** - Decoupled components communicating via queue
2. **Concurrency** - Multiple workers processing jobs in parallel
3. **Fault Tolerance** - Retry logic, health checks, graceful degradation
4. **API Design** - RESTful endpoints, proper status codes, error handling
5. **Database Design** - Schema design, migrations, ORM usage
6. **Software Engineering** - Clean code, separation of concerns, modular design

## Testing

### Manual Testing

```bash
# Submit multiple jobs
for i in {1..10}; do
  curl -X POST http://localhost:8000/jobs \
    -H "Content-Type: application/json" \
    -d "{\"command\": \"sleep 2 && echo Job $i\", \"max_retries\": 3}"
done

# Check queue status
redis-cli LLEN task_queue

# Query database
psql -h localhost -U myuser -d task_queue_db -c "SELECT * FROM jobs;"
```

## Future Enhancements

- [ ] Add job priority queues
- [ ] Add authentication and authorization
- [ ] Build web dashboard for monitoring
- [ ] Add job dependencies and workflows
- [ ] Support for distributed workers across multiple machines
- [ ] Add Docker containerization for easy deployment

## License

MIT License - feel free to use this project for learning and portfolio purposes.

## Author

Leo Silva - [Linkedin](https://linkedin.com/in/leo-silva-1b1981323) - [lsilv11@lsu.edu](mailto:lsilv11@lsu.edu)

