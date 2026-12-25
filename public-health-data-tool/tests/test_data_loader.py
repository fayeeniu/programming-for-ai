"""
Test module for data_loader.py

Tests the load_csv function to ensure it correctly loads CSV files
and handles various edge cases.
"""

import pytest
import pandas as pd
import os
import tempfile
from pathlib import Path
from src.data_loader import load_csv


class TestLoadCSV:
    """Test cases for the load_csv function."""

    def test_load_valid_csv_file(self):
        """Test loading a valid CSV file returns a pandas DataFrame."""
        # Create a temporary CSV file with valid data
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            tmp_file.write("country,date,cases,deaths\n")
            tmp_file.write("USA,2020-01-01,100,5\n")
            tmp_file.write("USA,2020-01-02,150,7\n")
            tmp_file.write("UK,2020-01-01,50,2\n")
            tmp_path = tmp_file.name

        try:
            # Load the CSV file
            result = load_csv(tmp_path)

            # Assertions
            assert isinstance(result, pd.DataFrame), "Result should be a pandas DataFrame"
            assert len(result) == 3, "DataFrame should have 3 rows"
            assert list(result.columns) == ["country", "date", "cases", "deaths"], \
                "Columns should match CSV headers"
            assert result.iloc[0]["country"] == "USA", "First row country should be USA"
            assert result.iloc[0]["cases"] == 100, "First row cases should be 100"
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_load_csv_file_not_found(self):
        """Test that loading a non-existent file raises an appropriate error."""
        non_existent_path = "/path/that/does/not/exist/data.csv"

        # Should raise FileNotFoundError or similar
        with pytest.raises((FileNotFoundError, pd.errors.EmptyDataError)):
            load_csv(non_existent_path)

    def test_load_empty_csv_file(self):
        """Test handling of an empty CSV file."""
        # Create an empty CSV file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            # File is empty (no content written)
            tmp_path = tmp_file.name

        try:
            # Load the empty CSV file
            result = load_csv(tmp_path)

            # An empty CSV should return an empty DataFrame
            assert isinstance(result, pd.DataFrame), "Result should be a pandas DataFrame"
            assert len(result) == 0, "DataFrame should be empty"
            assert len(result.columns) == 0, "DataFrame should have no columns"
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_load_csv_with_only_headers(self):
        """Test loading a CSV file with only headers and no data rows."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            tmp_file.write("country,date,cases\n")
            tmp_path = tmp_file.name

        try:
            result = load_csv(tmp_path)

            # Should return a DataFrame with headers but no rows
            assert isinstance(result, pd.DataFrame), "Result should be a pandas DataFrame"
            assert len(result) == 0, "DataFrame should have no rows"
            assert list(result.columns) == ["country", "date", "cases"], \
                "DataFrame should have correct column names"
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def test_load_csv_preserves_data_types(self):
        """Test that load_csv does not modify data types (raw loading)."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            tmp_file.write("country,date,value\n")
            tmp_file.write("USA,2020-01-01,100\n")
            tmp_file.write("UK,2020-01-02,200.5\n")
            tmp_path = tmp_file.name

        try:
            result = load_csv(tmp_path)

            # Should preserve data as loaded (no type conversion)
            assert isinstance(result, pd.DataFrame), "Result should be a pandas DataFrame"
            assert result.iloc[0]["country"] == "USA", "String values should be preserved"
            assert result.iloc[0]["date"] == "2020-01-01", "Date strings should be preserved as strings"
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
