"""
Tests for database module.

These tests will fail until database.py is implemented (TDD red phase).
"""

import pytest
import pandas as pd
import os
import tempfile
import sqlite3
from pathlib import Path
from datetime import datetime

# Try to import database functions, use stubs if not available yet
try:
    from src.database import (
        create_database,
        get_table_schema,
        save_to_database,
        read_from_database,
        create_record,
        read_records,
        update_record,
        delete_record,
        count_records
    )
except ImportError:
    # Stub functions for TDD red phase
    def create_database(*args, **kwargs):
        raise NotImplementedError("create_database not implemented yet")
    
    def get_table_schema(*args, **kwargs):
        raise NotImplementedError("get_table_schema not implemented yet")
    
    def save_to_database(*args, **kwargs):
        raise NotImplementedError("save_to_database not implemented yet")
    
    def read_from_database(*args, **kwargs):
        raise NotImplementedError("read_from_database not implemented yet")
    
    # CRUD operation stubs
    def create_record(*args, **kwargs):
        raise NotImplementedError("create_record not implemented yet")
    
    def read_records(*args, **kwargs):
        raise NotImplementedError("read_records not implemented yet")
    
    def update_record(*args, **kwargs):
        raise NotImplementedError("update_record not implemented yet")
    
    def delete_record(*args, **kwargs):
        raise NotImplementedError("delete_record not implemented yet")
    
    def count_records(*args, **kwargs):
        raise NotImplementedError("count_records not implemented yet")


class TestCreateDatabase:
    """Tests for database creation."""

    def test_create_database(self):
        """Creates a new database file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            create_database(db_path)
            
            assert os.path.exists(db_path), "Database file should be created"
            assert os.path.isfile(db_path), "Database path should be a file"

    def test_create_database_creates_table(self):
        """Creates the expected table structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (table_name,)
            )
            result = cursor.fetchone()
            conn.close()
            
            assert result is not None, f"Table '{table_name}' should be created"
            assert result[0] == table_name, f"Table name should be '{table_name}'"

    def test_create_database_with_custom_table_name(self):
        """Works with custom table names."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            custom_table = "health_data"
            
            create_database(db_path, table_name=custom_table)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (custom_table,)
            )
            result = cursor.fetchone()
            conn.close()
            
            assert result is not None, f"Custom table '{custom_table}' should be created"


class TestDatabaseTableStructure:
    """Tests for table structure validation."""

    def test_database_table_structure(self):
        """Table has correct column structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            schema = get_table_schema(db_path, table_name)
            expected_columns = ['location', 'date', 'new_cases', 'total_cases']
            
            assert schema is not None, "Schema should not be None"
            assert isinstance(schema, (list, dict)), "Schema should be a list or dict"
            
            if isinstance(schema, list):
                for col in expected_columns:
                    assert col in schema, f"Column '{col}' should be in table schema"
            elif isinstance(schema, dict):
                for col in expected_columns:
                    assert col in schema, f"Column '{col}' should be in table schema"

    def test_get_table_schema_returns_column_info(self):
        """Returns column information."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            schema = get_table_schema(db_path, table_name)
            
            assert schema is not None, "Schema should not be None"
            assert len(schema) > 0, "Schema should contain column information"

    def test_get_table_schema_nonexistent_table(self):
        """Handles nonexistent table gracefully."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            
            conn = sqlite3.connect(db_path)
            conn.close()
            
            with pytest.raises((ValueError, sqlite3.OperationalError)):
                get_table_schema(db_path, "nonexistent_table")


class TestSaveToDatabase:
    """Tests for saving DataFrames to database."""

    def test_save_to_database(self):
        """Saves a DataFrame to the database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            df = pd.DataFrame({
                'location': ['USA', 'UK', 'Canada'],
                'date': ['2020-01-01', '2020-01-02', '2020-01-03'],
                'new_cases': [100, 150, 200],
                'total_cases': [1000, 1150, 1350]
            })
            
            save_to_database(df, db_path, table_name)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            conn.close()
            
            assert count == 3, "Should have saved 3 rows to database"

    def test_save_to_database_preserves_data(self):
        """Preserves all data values correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            df = pd.DataFrame({
                'location': ['USA', 'UK'],
                'date': ['2020-01-01', '2020-01-02'],
                'new_cases': [100, 150],
                'total_cases': [1000, 1150]
            })
            
            save_to_database(df, db_path, table_name)
            result_df = read_from_database(db_path, table_name)
            
            assert len(result_df) == 2, "Should have 2 rows"
            assert result_df.iloc[0]['location'] == 'USA', "First location should be USA"
            assert result_df.iloc[0]['new_cases'] == 100, "First new_cases should be 100"
            assert result_df.iloc[1]['location'] == 'UK', "Second location should be UK"
            assert result_df.iloc[1]['new_cases'] == 150, "Second new_cases should be 150"

    def test_save_to_database_empty_dataframe(self):
        """Handles empty DataFrames."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            df = pd.DataFrame(columns=['location', 'date', 'new_cases', 'total_cases'])
            
            save_to_database(df, db_path, table_name)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            conn.close()
            
            assert count == 0, "Should have 0 rows for empty DataFrame"

    def test_save_to_database_appends_data(self):
        """Appends data instead of replacing on multiple saves."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            df1 = pd.DataFrame({
                'location': ['USA', 'UK'],
                'date': ['2020-01-01', '2020-01-02'],
                'new_cases': [100, 150],
                'total_cases': [1000, 1150]
            })
            save_to_database(df1, db_path, table_name)
            
            df2 = pd.DataFrame({
                'location': ['Canada', 'France'],
                'date': ['2020-01-03', '2020-01-04'],
                'new_cases': [200, 250],
                'total_cases': [1350, 1600]
            })
            save_to_database(df2, db_path, table_name)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            conn.close()
            
            assert count == 4, "Should have 4 rows total (2 + 2)"


class TestReadFromDatabase:
    """Tests for reading data from database."""

    def test_read_from_database(self):
        """Returns a DataFrame when reading from database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            df = pd.DataFrame({
                'location': ['USA', 'UK', 'Canada'],
                'date': ['2020-01-01', '2020-01-02', '2020-01-03'],
                'new_cases': [100, 150, 200],
                'total_cases': [1000, 1150, 1350]
            })
            save_to_database(df, db_path, table_name)
            
            result = read_from_database(db_path, table_name)
            
            assert isinstance(result, pd.DataFrame), "Result should be a pandas DataFrame"
            assert len(result) == 3, "Should have 3 rows"
            assert 'location' in result.columns, "Should have location column"
            assert 'date' in result.columns, "Should have date column"
            assert 'new_cases' in result.columns, "Should have new_cases column"
            assert 'total_cases' in result.columns, "Should have total_cases column"

    def test_read_from_database_with_filters(self):
        """Supports filtering when reading data."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            df = pd.DataFrame({
                'location': ['USA', 'UK', 'Canada', 'USA'],
                'date': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04'],
                'new_cases': [100, 150, 200, 250],
                'total_cases': [1000, 1150, 1350, 1600]
            })
            save_to_database(df, db_path, table_name)
            
            filters = {'location': 'USA'}
            result = read_from_database(db_path, table_name, filters=filters)
            
            assert len(result) == 2, "Should have 2 rows with location='USA'"
            assert all(result['location'] == 'USA'), "All rows should have location='USA'"

    def test_read_from_database_empty_table(self):
        """Returns empty DataFrame from empty table."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            result = read_from_database(db_path, table_name)
            
            assert isinstance(result, pd.DataFrame), "Result should be a DataFrame"
            assert len(result) == 0, "Should have 0 rows"
            expected_columns = ['location', 'date', 'new_cases', 'total_cases']
            for col in expected_columns:
                assert col in result.columns, f"Should have '{col}' column"


class TestDatabaseConnectionError:
    """Tests for error handling."""

    def test_database_connection_error_invalid_path(self):
        """Raises error for invalid database path."""
        invalid_path = "/invalid/path/that/does/not/exist/test.db"
        
        with pytest.raises((FileNotFoundError, OSError, sqlite3.OperationalError)):
            create_database(invalid_path)

    def test_read_from_database_nonexistent_file(self):
        """Raises error when reading from nonexistent file."""
        nonexistent_path = "/tmp/nonexistent_database.db"
        
        with pytest.raises((FileNotFoundError, sqlite3.OperationalError)):
            read_from_database(nonexistent_path, "covid_data")

    def test_save_to_database_nonexistent_file(self):
        """Raises error when saving to nonexistent file."""
        nonexistent_path = "/tmp/nonexistent_database.db"
        df = pd.DataFrame({
            'location': ['USA'],
            'date': ['2020-01-01'],
            'new_cases': [100],
            'total_cases': [1000]
        })
        
        with pytest.raises((FileNotFoundError, sqlite3.OperationalError)):
            save_to_database(df, nonexistent_path, "covid_data")


class TestDatabaseFilePermissions:
    """Tests for file permissions handling."""

    def test_database_file_permissions_read_only(self):
        """Handles read-only database file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            
            create_database(db_path)
            
            if os.name != 'nt':  # Not Windows
                os.chmod(db_path, 0o444)  # Read-only
                
                df = pd.DataFrame({
                    'location': ['USA'],
                    'date': ['2020-01-01'],
                    'new_cases': [100],
                    'total_cases': [1000]
                })
                
                with pytest.raises((PermissionError, sqlite3.OperationalError)):
                    save_to_database(df, db_path, "covid_data")
                
                os.chmod(db_path, 0o644)

    def test_database_file_permissions_directory_not_writable(self):
        """Placeholder for directory permission tests."""
        pass


class TestDatabaseTransactionRollback:
    """Tests for transaction rollback."""

    def test_database_transaction_rollback(self):
        """Rolls back transactions on error."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            df1 = pd.DataFrame({
                'location': ['USA', 'UK'],
                'date': ['2020-01-01', '2020-01-02'],
                'new_cases': [100, 150],
                'total_cases': [1000, 1150]
            })
            save_to_database(df1, db_path, table_name)
            
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            initial_count = cursor.fetchone()[0]
            conn.close()
            
            # Try saving invalid data that should cause rollback
            df2 = pd.DataFrame({
                'location': ['Canada'],
                'date': ['2020-01-03'],
                'new_cases': [200],
                'total_cases': [1350],
                'invalid_column': ['invalid']  # Extra column that might cause error
            })
            
            try:
                save_to_database(df2, db_path, table_name)
            except Exception:
                # Verify rollback worked
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                final_count = cursor.fetchone()[0]
                conn.close()
                
                assert final_count == initial_count, \
                    "Transaction should be rolled back, count should remain same"


class TestCRUDOperations:
    """Tests for CRUD (Create, Read, Update, Delete) operations."""

    def test_create_record(self):
        """Tests creating a single record in the database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            record = {
                'location': 'USA',
                'date': '2020-01-01',
                'new_cases': 100,
                'total_cases': 1000
            }
            
            record_id = create_record(db_path, table_name, record)
            
            assert record_id is not None, "create_record should return a record ID"
            assert isinstance(record_id, int), "Record ID should be an integer"
            
            # Verify record was created
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name} WHERE id=?", (record_id,))
            result = cursor.fetchone()
            conn.close()
            
            assert result is not None, "Record should exist in database"
            assert result[1] == 'USA', "Location should match"
            assert result[2] == '2020-01-01', "Date should match"
            assert result[3] == 100.0, "New cases should match"
            assert result[4] == 1000.0, "Total cases should match"

    def test_read_records(self):
        """Tests reading records from the database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            # Create multiple records
            record1 = {'location': 'USA', 'date': '2020-01-01', 'new_cases': 100, 'total_cases': 1000}
            record2 = {'location': 'UK', 'date': '2020-01-02', 'new_cases': 150, 'total_cases': 1150}
            record3 = {'location': 'USA', 'date': '2020-01-03', 'new_cases': 200, 'total_cases': 1350}
            
            create_record(db_path, table_name, record1)
            create_record(db_path, table_name, record2)
            create_record(db_path, table_name, record3)
            
            # Read all records
            all_records = read_records(db_path, table_name)
            
            assert len(all_records) == 3, "Should have 3 records"
            
            # Read with filter
            filtered_records = read_records(db_path, table_name, filters={'location': 'USA'})
            
            assert len(filtered_records) == 2, "Should have 2 records with location='USA'"
            assert all(r['location'] == 'USA' for r in filtered_records), \
                "All filtered records should have location='USA'"
            
            # Read with limit
            limited_records = read_records(db_path, table_name, limit=2)
            
            assert len(limited_records) <= 2, "Should have at most 2 records"

    def test_update_record(self):
        """Tests updating an existing record."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            # Create a record
            record = {'location': 'USA', 'date': '2020-01-01', 'new_cases': 100, 'total_cases': 1000}
            record_id = create_record(db_path, table_name, record)
            
            # Update the record
            updates = {'new_cases': 200, 'total_cases': 1200}
            update_record(db_path, table_name, record_id, updates)
            
            # Verify update
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name} WHERE id=?", (record_id,))
            result = cursor.fetchone()
            conn.close()
            
            assert result is not None, "Record should still exist"
            assert result[3] == 200.0, "New cases should be updated to 200"
            assert result[4] == 1200.0, "Total cases should be updated to 1200"
            assert result[1] == 'USA', "Location should remain unchanged"
            assert result[2] == '2020-01-01', "Date should remain unchanged"

    def test_delete_record(self):
        """Tests deleting a record from the database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            # Create multiple records
            record1 = {'location': 'USA', 'date': '2020-01-01', 'new_cases': 100, 'total_cases': 1000}
            record2 = {'location': 'UK', 'date': '2020-01-02', 'new_cases': 150, 'total_cases': 1150}
            
            id1 = create_record(db_path, table_name, record1)
            id2 = create_record(db_path, table_name, record2)
            
            # Delete one record
            delete_record(db_path, table_name, id1)
            
            # Verify deletion
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            cursor.execute(f"SELECT * FROM {table_name} WHERE id=?", (id1,))
            deleted_record = cursor.fetchone()
            cursor.execute(f"SELECT * FROM {table_name} WHERE id=?", (id2,))
            remaining_record = cursor.fetchone()
            conn.close()
            
            assert count == 1, "Should have 1 record remaining"
            assert deleted_record is None, "Deleted record should not exist"
            assert remaining_record is not None, "Other record should still exist"

    def test_crud_integration(self):
        """Tests complete CRUD workflow integration."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            # Create
            record = {'location': 'Canada', 'date': '2020-01-01', 'new_cases': 50, 'total_cases': 500}
            record_id = create_record(db_path, table_name, record)
            assert record_id is not None, "Record should be created"
            
            # Read
            records = read_records(db_path, table_name, filters={'location': 'Canada'})
            assert len(records) == 1, "Should find the created record"
            assert records[0]['new_cases'] == 50, "New cases should match"
            
            # Update
            updates = {'new_cases': 75, 'total_cases': 575}
            update_record(db_path, table_name, record_id, updates)
            
            updated_records = read_records(db_path, table_name, filters={'id': record_id})
            assert len(updated_records) == 1, "Should find updated record"
            assert updated_records[0]['new_cases'] == 75, "New cases should be updated"
            
            # Delete
            delete_record(db_path, table_name, record_id)
            
            final_records = read_records(db_path, table_name, filters={'location': 'Canada'})
            assert len(final_records) == 0, "Record should be deleted"

    def test_create_record_invalid_data(self):
        """Tests creating record with invalid data."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            # Missing required field
            invalid_record = {'location': 'USA', 'date': '2020-01-01'}
            
            with pytest.raises((ValueError, KeyError, sqlite3.IntegrityError)):
                create_record(db_path, table_name, invalid_record)
            
            # Invalid data type
            invalid_record2 = {
                'location': 'USA',
                'date': '2020-01-01',
                'new_cases': 'not_a_number',  # Should be numeric
                'total_cases': 1000
            }
            
            with pytest.raises((ValueError, TypeError, sqlite3.OperationalError)):
                create_record(db_path, table_name, invalid_record2)

    def test_update_nonexistent_record(self):
        """Tests updating a record that does not exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            nonexistent_id = 99999
            updates = {'new_cases': 200}
            
            with pytest.raises((ValueError, sqlite3.OperationalError)):
                update_record(db_path, table_name, nonexistent_id, updates)

    def test_delete_nonexistent_record(self):
        """Tests deleting a record that does not exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            nonexistent_id = 99999
            
            # Should either raise an error or return gracefully
            # Both behaviors are acceptable, but should not crash
            try:
                delete_record(db_path, table_name, nonexistent_id)
                # If no exception, verify no records were affected
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                conn.close()
                assert count == 0, "No records should exist"
            except (ValueError, sqlite3.OperationalError):
                # Exception is also acceptable
                pass

    def test_sql_injection_prevention(self):
        """Tests that CRUD operations prevent SQL injection attacks."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            # Try SQL injection in location field
            malicious_record = {
                'location': "'; DROP TABLE covid_data; --",
                'date': '2020-01-01',
                'new_cases': 100,
                'total_cases': 1000
            }
            
            # Should either sanitize the input or raise an error, but not execute SQL
            try:
                record_id = create_record(db_path, table_name, malicious_record)
                
                # If record was created, verify table still exists
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                    (table_name,)
                )
                result = cursor.fetchone()
                conn.close()
                
                assert result is not None, "Table should still exist after SQL injection attempt"
                
                # Verify the malicious string was stored as data, not executed
                records = read_records(db_path, table_name, filters={'id': record_id})
                assert len(records) == 1, "Record should exist"
                assert "DROP TABLE" in records[0]['location'], \
                    "Malicious string should be stored as data, not executed"
            except (ValueError, sqlite3.OperationalError):
                # Rejecting malicious input is also acceptable
                pass
            
            # Try SQL injection in filters
            create_record(db_path, table_name, {
                'location': 'USA',
                'date': '2020-01-01',
                'new_cases': 100,
                'total_cases': 1000
            })
            
            malicious_filters = {'location': "'; DROP TABLE covid_data; --"}
            
            try:
                records = read_records(db_path, table_name, filters=malicious_filters)
                # Should return empty or raise error, but not execute SQL
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                    (table_name,)
                )
                result = cursor.fetchone()
                conn.close()
                
                assert result is not None, "Table should still exist after SQL injection in filters"
            except (ValueError, sqlite3.OperationalError):
                # Rejecting malicious input is acceptable
                pass

    def test_count_records(self):
        """Tests counting records in the database."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            table_name = "covid_data"
            
            create_database(db_path, table_name=table_name)
            
            # Create multiple records
            record1 = {'location': 'USA', 'date': '2020-01-01', 'new_cases': 100, 'total_cases': 1000}
            record2 = {'location': 'UK', 'date': '2020-01-02', 'new_cases': 150, 'total_cases': 1150}
            record3 = {'location': 'USA', 'date': '2020-01-03', 'new_cases': 200, 'total_cases': 1350}
            
            create_record(db_path, table_name, record1)
            create_record(db_path, table_name, record2)
            create_record(db_path, table_name, record3)
            
            # Count all records
            total_count = count_records(db_path, table_name)
            assert total_count == 3, "Should have 3 records total"
            
            # Count with filter
            usa_count = count_records(db_path, table_name, filters={'location': 'USA'})
            assert usa_count == 2, "Should have 2 records with location='USA'"
            
            # Count with no matches
            no_match_count = count_records(db_path, table_name, filters={'location': 'France'})
            assert no_match_count == 0, "Should have 0 records with location='France'"
            
            # Count empty table
            empty_db_path = os.path.join(tmpdir, "empty.db")
            create_database(empty_db_path, table_name=table_name)
            empty_count = count_records(empty_db_path, table_name)
            assert empty_count == 0, "Empty table should have 0 records"

