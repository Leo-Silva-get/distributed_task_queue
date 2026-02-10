import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Creating the retry job class
class RetryJob:
    
    # Creating the retry job constructor. Delay is the wait time before trying again with a failed job.
    def __init__(self, delay: int = 1, max_delay: int = 60, exp_backoff: bool = True):
        self.delay = delay
        self.max_delay = max_delay
        self.exp_backoff = exp_backoff

    
    # Calculates the delay for each retry attempt
    def calculate_delay(self, retry_count: int) -> int:
        # Exponential backoff is true the wait time will become exponentially larger everytime the job fails.
        if self.exp_backoff:
            delay = self.delay * (2 ** retry_count)
        else:
            delay = self.delay

        return min(delay, self.max_delay)

    # Checks if the job has exceeded the max_retry limit.
    def check_retries(self, retry_count: int, max_retries: int) -> bool:
        return retry_count < max_retries

    
    # Function that will use the calculated delay and wait until trying again.
    def wait_before_retry(self, retry_count: int):
        delay = self.calculate_delay(retry_count)
        logger.info("Waiting {delay} seconds before retry {retry_count + 1}")
        time.sleep(delay)







