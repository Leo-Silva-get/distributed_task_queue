import sys
from pathlib import Path
import time

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from common.logging import logging_setup
from task_queue.redis_queue import RedisQueue

logging_setup()

# Test connection to redis
def test_redis_connection():
    print("\nTesting Redis Connection\n")
    
    try:
        queue = RedisQueue(host="localhost", port="6379", queue_name="test_queue")
        assert queue.health_check(), "Health Check Failed"
        print("Connected to Redis Successfully")
        queue.close()
        return True
    except Exception as e:
        print(f"Connection test failed: {e}")
        return False

# Test the push and pull methods
def test_push_pull():
    print("\nTesting Push and Pull Functions\n")

    try:
        queue = RedisQueue(host="localhost", port="6379", queue_name="test_queue")
        queue.clear_queue()

        jobs = ["Job_1", "Job_2", "Job_3"]
        for job in jobs:
            result = queue.push_job(job)
            assert result, f"Failed to push {job}"
            print(f"Pushed {job}")

        length = queue.get_queue_length()
        assert length == 3, f"Queue length should be 3 it is: {length}"
        print("Passed queue length test")

        for job in jobs:
            job_pulled = queue.pull_job(timeout=2)
            assert job == job_pulled, f"Failed to pull correct job the expected job was {job}"
            print(f"Pulled {job}")
        
        length = queue.get_queue_length()
        assert length == 0, f"Queue length should be 0 it is: {length}"
        print("Passed queue length test")
        
        length = queue.get_processing_length()
        assert length == 3, f"Processing length should be 3 it is: {length}"
        print("Passed processing queue length test")

        for job in jobs:
            result = queue.acknowledge_job(job)
            assert result, f"Failed to ascknoledge job: {job}"
            print(f"Job acknoledged {job}")

        length = queue.get_processing_length()
        assert length == 0, f"Processing length should be 0 it is: {length}"
        print("Passed processing queue length test")

        queue.close()
        return True
    
    except AssertionError as e:
        print(f"Test failed: {e}")
        queue.close()
        return False
    except Exception as e:
        print(f"Test failed unexpectedly: {e}")
        queue.close()
        return False


# Test pull request with a timeout to see if it waits
def test_timeout():
    print("\nTesting timeout upon pull from empty queue\n")

    try:
        queue = RedisQueue(host="localhost", port=6379, queue_name="test_queue")
        queue.clear_queue()

        start_time = time.time()
        job = queue.pull_job(timeout=2)
        time_elapsed = time.time() - start_time

        assert job == None, f"Job should be none: {job}"
        assert 1.5 < time_elapsed < 3.0, f"Timeout should have lasted two seconds but was {time_elapsed}"
        print(f"Timeout worked as expected with time elapsed: {time_elapsed}")

        queue.close()
        return True

    except AssertionError as e:
        print(f"Test failed: {e}")
        queue.close()
        return False
    except Exception as e:
        print(f"Test failed unexpectedly: {e}")


# Test the requeue functionality upon a failed job
def test_requeue():
    print("\nTesting Requeue upon failed job\n")

    try:
        queue = RedisQueue(host="localhost", port=6379, queue_name="test_queue")
        queue.clear_queue()

        job = "job-1"

        queue.push_job(job)
        queue.pull_job(timeout=2)

        queue.requeue_job(job)
        print("Job has been requeued: {job}")

        length = queue.get_queue_length()
        assert length == 1, f"The length should be 1 it is: {length}"
        length = queue.get_processing_length()
        assert length == 0, f"The length should be 0 it is: {length}"

        queue.pull_job(timeout=2)

        length = queue.get_queue_length()
        assert length == 0, f"The length should be 0 it is: {length}"
        length = queue.get_processing_length()
        assert length == 1, f"The length should be 1 it is: {length}"

        print("Job has been requeue and successfully pulled again")
        queue.close()
        return True

    except AssertionError as e:
        print(f"Test failed: {e}")
        queue.close()
        return False
    except Exception as e:
        print(f"Test failed unexpectedly: {e}")
        queue.close()
        return False
   

# Test the stats function
def test_stats():
    print("\nTesting queue stats\n")

    try:
        queue = RedisQueue(host="localhost", port=6379, queue_name="test_queue")
        queue.clear_queue()

        queue.push_job("job-1")
        queue.push_job("job-2")
        queue.push_job("job-3")
        queue.pull_job(timeout=2)

        stats = queue.get_stats()
        print(f"Stats: {stats}")

        assert stats["pending_jobs"] == 2, "There should only be 2 pending jobs"
        assert stats["processing_jobs"] == 1, "There should only be 1 processing job"
        assert stats["connected"] == True, "Connection should be true"

        print("\nAll stats are correct\n")

        queue.close()
        return True

    except AssertionError as e:
        print(f"Test failed: {e}")
        queue.close()
        return False
    except Exception as e:
        print(f"Test failed unexpectedly: {e}")
        queue.close()
        return False


# Function that will run all of the tests of the other functions and see if they all were successful
def run_tests():
    print("\nRunning all tests\n")

    tests = [test_redis_connection, test_push_pull, test_timeout, test_requeue, test_stats]
    results = []

    for test in tests:
        try:
            result = test()
            results.append(result)

        except Exception as e:
            print("Testing Crashed: {e}")
            results.append(False)

    print("\n\nTesting Results\n\n")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/ {total}")

    if passed == total:
        print("\nAll tests passed!\n")
    else:
        print("\nSome test failed\n")

    return passed == total

success = run_tests()

if success:
    print("Congrats on passing ever test")
