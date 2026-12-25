"""
Test module for exporter.py

Tests the export_dataframe_to_csv function to ensure it correctly exports
DataFrames to CSV files and handles various edge cases.
"""

import pytest
import pandas as pd
import os
import tempfile
from pathlib import Path
from src.exporter import export_dataframe_to_csv


class TestExportDataframeToCSV:
    """Test cases for the export_dataframe_to_csv function."""

    @pytest.fixture
    def sample_dataframe(self):
        """Create a sample DataFrame for testing."""
        return pd.DataFrame({
            'location': ['USA', 'UK', 'Canada'],
            'date': pd.to_datetime(['2020-01-01', '2020-01-02', '2020-01-03']),
            'new_cases': [100, 150, 200],
            'total_cases': [1000, 1150, 1350]
        })

    def test_export_non_empty_dataframe(self, sample_dataframe):
        """Test successfully exporting a non-empty DataFrame to CSV."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            output_path = tmp_file.name

        try:
            # Export the DataFrame
            export_dataframe_to_csv(sample_dataframe, output_path)

            # Verify file was created
            assert os.path.exists(output_path), "CSV file should be created"

            # Read back and verify contents
            loaded_df = pd.read_csv(output_path)
            assert len(loaded_df) == 3, "CSV should contain 3 rows"
            assert list(loaded_df.columns) == ['location', 'date', 'new_cases', 'total_cases'], \
                "Columns should match"

            # Verify data integrity
            assert loaded_df.iloc[0]['location'] == 'USA'
            assert loaded_df.iloc[0]['new_cases'] == 100
            assert loaded_df.iloc[1]['location'] == 'UK'
            assert loaded_df.iloc[2]['location'] == 'Canada'
        finally:
            # Clean up
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_export_empty_dataframe_with_columns(self):
        """Test exporting an empty DataFrame with columns creates CSV with headers."""
        empty_df = pd.DataFrame(columns=['location', 'date', 'new_cases', 'total_cases'])

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            output_path = tmp_file.name

        try:
            # Export the empty DataFrame
            export_dataframe_to_csv(empty_df, output_path)

            # Verify file was created
            assert os.path.exists(output_path), "CSV file should be created"

            # Read back and verify it has headers but no data rows
            loaded_df = pd.read_csv(output_path)
            assert len(loaded_df) == 0, "CSV should have no data rows"
            assert list(loaded_df.columns) == ['location', 'date', 'new_cases', 'total_cases'], \
                "CSV should have column headers"
        finally:
            # Clean up
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_export_invalid_output_path(self, sample_dataframe):
        """Test that providing an invalid output path raises an appropriate exception."""
        # Try to write to a non-existent directory
        invalid_path = "/nonexistent/directory/file.csv"

        # Should raise an appropriate exception (PermissionError or FileNotFoundError)
        with pytest.raises((PermissionError, FileNotFoundError, OSError)):
            export_dataframe_to_csv(sample_dataframe, invalid_path)

    def test_export_original_dataframe_not_modified(self, sample_dataframe):
        """Test that the original DataFrame is not modified during export."""
        original_copy = sample_dataframe.copy()

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            output_path = tmp_file.name

        try:
            # Export the DataFrame
            export_dataframe_to_csv(sample_dataframe, output_path)

            # Verify original DataFrame is unchanged
            pd.testing.assert_frame_equal(sample_dataframe, original_copy), \
                "Original DataFrame should not be modified"
        finally:
            # Clean up
            if os.path.exists(output_path):
                os.unlink(output_path)

    def test_export_creates_directory_if_needed(self, sample_dataframe):
        """Test that export can create parent directories if they don't exist."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            # Create a path with a subdirectory that doesn't exist yet
            output_path = os.path.join(tmp_dir, 'subdir', 'output.csv')

            # Export should create the subdirectory
            export_dataframe_to_csv(sample_dataframe, output_path)

            # Verify file was created
            assert os.path.exists(output_path), "CSV file should be created in subdirectory"

            # Verify contents
            loaded_df = pd.read_csv(output_path)
            assert len(loaded_df) == 3, "CSV should contain 3 rows"

    def test_export_overwrites_existing_file(self, sample_dataframe):
        """Test that exporting to an existing file overwrites it."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            output_path = tmp_file.name
            # Write some initial content
            tmp_file.write("old,data\n1,2\n")

        try:
            # Export new DataFrame
            export_dataframe_to_csv(sample_dataframe, output_path)

            # Verify file was overwritten with new content
            loaded_df = pd.read_csv(output_path)
            assert len(loaded_df) == 3, "File should be overwritten with new data"
            assert 'location' in loaded_df.columns, "Should have new columns"
            assert 'old' not in loaded_df.columns, "Old columns should be gone"
        finally:
            # Clean up
            if os.path.exists(output_path):
                os.unlink(output_path)
