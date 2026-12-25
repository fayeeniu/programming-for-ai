"""
Logging module for public health data analysis tool.

This module provides functionality to log high-level user actions to a log file.
It is implemented as an extension feature to support traceability.
"""

from datetime import datetime
from pathlib import Path


def log_action(message, logfile_path="logs/app.log"):
    """
    Log a user action to a log file with a timestamp.

    This function writes a log entry containing a timestamp and message to
    the specified log file. If the log file or its parent directory does not
    exist, they will be created automatically. Multiple calls to this function
    will append new entries to the same file.

    Args:
        message (str): The action message to log.
        logfile_path (str, optional): Path to the log file. Defaults to "logs/app.log".

    Returns:
        None: The function writes to a file but does not return any value.

    Example:
        >>> log_action("User loaded data from file.csv")
        >>> log_action("User filtered data by location", "logs/custom.log")
    """
    # Convert to Path object for better path handling
    log_file = Path(logfile_path)

    # Create parent directories if they don't exist
    log_file.parent.mkdir(parents=True, exist_ok=True)

    # Get current timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Format log entry: timestamp - message
    log_entry = f"{timestamp} - {message}\n"

    # Append to log file (creates file if it doesn't exist)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(log_entry)
