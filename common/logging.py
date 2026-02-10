import sys
import logging

# Sets up the logger for all files
def logging_setup(level=logging.INFO):
    
    # Defines the format for logs
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
    
    # Sets the output to stdout
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    
    # Creates a file app.log which contains all logs
    file_handler = logging.FileHandler("app.log")
    file_handler.setFormatter(formatter)
    
    # Setting the root_logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    return root_logger
