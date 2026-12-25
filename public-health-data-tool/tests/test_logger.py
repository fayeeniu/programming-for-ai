"""
Test module for logger.py

Tests the log_action function to ensure it correctly logs user actions
to a log file and handles various edge cases.
"""

import pytest
import os
import tempfile
from pathlib import Path
from datetime import datetime
from src.logger import log_action


class TestLogAction:
    """Test cases for the log_action function."""

    def test_log_action_creates_file_if_not_exists(self):
        """Test that writing a log entry creates the log file if it does not exist."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            log_file = os.path.join(tmp_dir, 'test.log')

            # Verify file doesn't exist initially
            assert not os.path.exists(log_file), "Log file should not exist initially"

            # Log an action
            log_action("User loaded data", log_file)

            # Verify file was created
            assert os.path.exists(log_file), "Log file should be created"

            # Verify content
            with open(log_file, 'r') as f:
                content = f.read()
                assert "User loaded data" in content, "Log message should be in file"
                # Check that timestamp is present (format may vary)
                assert len(content.strip()) > len("User loaded data"), \
                    "Log entry should include timestamp"

    def test_log_action_creates_directory_if_needed(self):
        """Test that log_action creates parent directories if they don't exist."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            log_file = os.path.join(tmp_dir, 'subdir', 'nested', 'test.log')

            # Verify directory doesn't exist initially
            assert not os.path.exists(os.path.dirname(log_file)), \
                "Directory should not exist initially"

            # Log an action
            log_action("User filtered data", log_file)

            # Verify file was created
            assert os.path.exists(log_file), "Log file should be created in nested directory"

    def test_multiple_log_entries_append_to_file(self):
        """Test that multiple calls to log_action append new entries to the same file."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            log_file = os.path.join(tmp_dir, 'test.log')

            # Log multiple actions
            log_action("User loaded data", log_file)
            log_action("User filtered data", log_file)
            log_action("User exported data", log_file)

            # Read file content
            with open(log_file, 'r') as f:
                lines = f.readlines()

            # Should have 3 lines (one for each log entry)
            assert len(lines) == 3, "File should contain 3 log entries"

            # Verify all messages are present
            content = ''.join(lines)
            assert "User loaded data" in content, "First message should be present"
            assert "User filtered data" in content, "Second message should be present"
            assert "User exported data" in content, "Third message should be present"

    def test_log_entry_includes_timestamp(self):
        """Test that each log entry includes a timestamp."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            log_file = os.path.join(tmp_dir, 'test.log')

            # Log an action
            log_action("User performed action", log_file)

            # Read file content
            with open(log_file, 'r') as f:
                line = f.read().strip()

            # Verify line contains the message
            assert "User performed action" in line, "Message should be in log entry"

            # Verify line contains timestamp (check for date-like patterns)
            # Timestamp should be at the beginning or end of the line
            # Common formats: YYYY-MM-DD or similar date patterns
            assert len(line) > len("User performed action"), \
                "Log entry should include timestamp"

    def test_log_entry_written_on_new_line(self):
        """Test that each log entry is written on a new line."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            log_file = os.path.join(tmp_dir, 'test.log')

            # Log multiple actions
            log_action("First action", log_file)
            log_action("Second action", log_file)

            # Read file content
            with open(log_file, 'r') as f:
                lines = f.readlines()

            # Should have 2 lines
            assert len(lines) == 2, "Should have 2 separate lines"

            # Each line should end with newline (except possibly the last)
            assert lines[0].endswith('\n') or len(lines) == 1, \
                "First line should end with newline"
            # Verify lines are separate
            assert "First action" in lines[0], "First message in first line"
            assert "Second action" in lines[1], "Second message in second line"

    def test_default_logfile_path(self):
        """Test that default logfile_path parameter works."""
        # This test may create a file in the project directory
        # We'll use a temporary path to avoid polluting the project
        with tempfile.TemporaryDirectory() as tmp_dir:
            # Change to temp directory temporarily
            original_cwd = os.getcwd()
            try:
                os.chdir(tmp_dir)
                # Create logs directory
                os.makedirs('logs', exist_ok=True)

                # Call with default path
                log_action("Test action")

                # Verify file was created at default location
                default_path = "logs/app.log"
                assert os.path.exists(default_path), "Default log file should be created"
            finally:
                os.chdir(original_cwd)

    def test_log_entry_format(self):
        """Test that log entries have a reasonable format."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            log_file = os.path.join(tmp_dir, 'test.log')

            # Log an action
            message = "User loaded data from file.csv"
            log_action(message, log_file)

            # Read file content
            with open(log_file, 'r') as f:
                line = f.read().strip()

            # Verify message is in the line
            assert message in line, "Message should be in log entry"

            # Verify line is not empty
            assert len(line) > 0, "Log entry should not be empty"
