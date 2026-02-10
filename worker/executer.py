import subprocess
import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Creating the job executer class.
class JobExecuter:

    def __init__(self, timeout: int = 300):
        self.timeout = timeout
    
    # Function to execute job commands to be used by workers
    def execute(self, command: str) -> Dict[str, Any]:
        start_time = datetime.utcnow()
        
        # Use subprocess to run the commands then save and return the result 
        try: 
            logger.info(f"Executing command: {command}")

            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=self.timeout, check=False)

            end_time = datetime.utcnow()
            execution_time = (end_time - start_time).total_seconds()

            success = result.returncode == 0

            execution_results = {
                    "success": success, 
                    "stdout": result.stdout, 
                    "stderr": result.stderr, 
                    "exit_code": result.returncode, 
                    "execution_time": execution_time, 
                    "error": None
                }

            if success:
                logger.info(f"Command Successfully run in {execution_time:.2f}s")
            else:
                logger.warning(f"Command Failed to run with exit code {result.returncode}")

            return execution_results
        
        # Handle error if the job taskes longer than the self.timeout
        except subprocess.TimeoutExpired:
            end_time = datetime.utcnow()
            execution_time = (end_time - start_time).total_seconds()

            logger.error(f"Command Failed to run in the given time: {self.timeout}s")

            return {
                    "success": False, 
                    "stdout": "", 
                    "stderr": "", 
                    "exit_code": -1, 
                    "execution_time": execution_time, 
                    "error": f"Command timed out after {self.timeout} seconds"
                    }

        except Exception as e:
            end_time = datetime.utcnow()
            execution_time = (end_time - start_time).total_seconds()

            logger.error(f"Execution error: {str(e)}")

            return {"success": False, "stdout": "", "stderr": "", "exit_code": -1, "execution_time": execution_time}

            
