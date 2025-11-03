import logging
import os
from datetime import date
current_date = date.today()

def file_creator(filename):
    """Creates and returns a logger instance for a given filename."""
    # FIX: Add encoding='utf-8' to handle all character types, especially
    # those found in error messages from external libraries like Playwright.
    handler = logging.FileHandler(filename, encoding='utf-8') 
    
    # Define a simple format for the log entries
    formatter = logging.Formatter('%(levelname)s: %(message)s')
    handler.setFormatter(formatter)
    
    logger = logging.getLogger(filename)

    if not logger.handlers:  # Avoid adding multiple handlers
        logger.setLevel(logging.INFO)
        logger.addHandler(handler)
    return logger

# Use a dynamic log file path based on the date
log_file_mapping = {
    'info': f"Logs/naukri_agent.log-{current_date}.txt",
    'error': f"Logs/naukri_agent.log-{current_date}.txt"
}

# Initialize loggers
loggers = {log_type: file_creator(file_path) for log_type, file_path in log_file_mapping.items()}

def logw(logtype, message):
    """Writes a message to the appropriate log file."""

    logtype = logtype.lower()
    if logtype not in loggers:
        return  # Log type not configured

    logger = loggers[logtype]

    if logtype == 'info':
        logger.info(message)
    elif logtype == 'error':
        logger.error(message)
