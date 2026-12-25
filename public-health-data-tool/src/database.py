"""
Database module for storing and retrieving public health data.

Handles SQLite database operations - creating tables, saving DataFrames,
and reading data with optional filtering.
"""

import sqlite3
import pandas as pd
from pathlib import Path
from typing import Optional, Dict, List, Union, Any


def create_database(db_path: Union[str, Path], table_name: str = "covid_data") -> None:
    """Create a new SQLite database and table. Columns: location, date, new_cases, total_cases."""
    db_path_obj = Path(db_path)
    
    db_path_obj.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check table name is safe
        if not table_name.replace('_', '').replace('-', '').isalnum():
            raise ValueError(f"Invalid table name: {table_name}")
        
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT NOT NULL,
            date TEXT NOT NULL,
            new_cases REAL,
            total_cases REAL
        )
        """
        
        cursor.execute(create_table_query)
        
        # Add indexes to speed things up
        cursor.execute(f"CREATE INDEX IF NOT EXISTS idx_location ON {table_name}(location)")
        cursor.execute(f"CREATE INDEX IF NOT EXISTS idx_date ON {table_name}(date)")
        
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        raise sqlite3.OperationalError(f"Error creating database: {e}")
    finally:
        conn.close()


def get_table_schema(db_path: Union[str, Path], table_name: str) -> List[str]:
    """Get a list of column names from the table."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Table '{table_name}' does not exist in database")
        
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        # Column name is at index 1
        column_names = [col[1] for col in columns]
        
        return column_names
    except sqlite3.Error as e:
        raise sqlite3.OperationalError(f"Error reading table schema: {e}")
    finally:
        conn.close()


def save_to_database(
    df: pd.DataFrame,
    db_path: Union[str, Path],
    table_name: str,
    if_exists: str = "append"
) -> None:
    """Save a DataFrame to the database. Needs columns: location, date, new_cases, total_cases."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    required_columns = ['location', 'date', 'new_cases', 'total_cases']
    
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(
            f"DataFrame missing required columns: {', '.join(missing_columns)}"
        )
    
    # Just save what we need
    df_to_save = df[required_columns].copy()
    
    # Convert dates to strings
    if pd.api.types.is_datetime64_any_dtype(df_to_save['date']):
        df_to_save['date'] = df_to_save['date'].dt.strftime('%Y-%m-%d')
    
    try:
        conn = sqlite3.connect(db_path)
        df_to_save.to_sql(
            name=table_name,
            con=conn,
            if_exists=if_exists,
            index=False,
            method='multi'
        )
        conn.commit()
        conn.close()
    except sqlite3.OperationalError as e:
        # Check if it's a permission issue
        if "readonly" in str(e).lower() or "locked" in str(e).lower():
            raise PermissionError(f"Cannot write to database: {db_path}")
        raise sqlite3.OperationalError(f"Error saving to database: {e}")
    except Exception as e:
        raise sqlite3.OperationalError(f"Unexpected error saving to database: {e}")


def read_from_database(
    db_path: Union[str, Path],
    table_name: str,
    filters: Optional[Dict[str, Any]] = None
) -> pd.DataFrame:
    """Read data from the database. filters is a dict like {'location': 'USA'}."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    conn = sqlite3.connect(db_path)
    
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Table '{table_name}' does not exist in database")
        
        query = f"SELECT * FROM {table_name}"
        params = []
        
        if filters:
            # Use parameterized queries for safety
            conditions = []
            for column, value in filters.items():
                if not column.replace('_', '').replace('-', '').isalnum():
                    raise ValueError(f"Invalid column name: {column}")
                conditions.append(f"{column} = ?")
                params.append(value)
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        df = pd.read_sql_query(query, conn, params=params)
        
        # Convert date strings back to datetime
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        
        return df
    except sqlite3.Error as e:
        raise sqlite3.OperationalError(f"Error reading from database: {e}")
    finally:
        conn.close()


def _validate_column_name(column: str) -> None:
    """Check if column name is safe for SQL queries."""
    if not column.replace('_', '').replace('-', '').isalnum():
        raise ValueError(f"Invalid column name: {column}")


def _validate_table_name(table_name: str) -> None:
    """Check if table name is safe for SQL queries."""
    if not table_name.replace('_', '').replace('-', '').isalnum():
        raise ValueError(f"Invalid table name: {table_name}")


def create_record(
    db_path: Union[str, Path],
    table_name: str,
    record_dict: Dict[str, Any]
) -> int:
    """Create a new record in the database. Returns the new record's ID."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    _validate_table_name(table_name)
    
    required_fields = ['location', 'date', 'new_cases', 'total_cases']
    missing_fields = [field for field in required_fields if field not in record_dict]
    if missing_fields:
        raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")
    
    # Convert to proper types
    try:
        location = str(record_dict['location'])
        date = str(record_dict['date'])
        new_cases = float(record_dict['new_cases'])
        total_cases = float(record_dict['total_cases'])
    except (ValueError, TypeError) as e:
        raise ValueError(f"Invalid data type in record: {e}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Make sure table exists
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Table '{table_name}' does not exist in database")
        
        # Use parameterized query to avoid SQL injection
        insert_query = f"""
        INSERT INTO {table_name} (location, date, new_cases, total_cases)
        VALUES (?, ?, ?, ?)
        """
        
        cursor.execute(insert_query, (location, date, new_cases, total_cases))
        conn.commit()
        
        return cursor.lastrowid
    except sqlite3.Error as e:
        conn.rollback()
        raise sqlite3.OperationalError(f"Error creating record: {e}")
    finally:
        conn.close()


def read_records(
    db_path: Union[str, Path],
    table_name: str,
    filters: Optional[Dict[str, Any]] = None,
    limit: Optional[int] = None
) -> List[Dict[str, Any]]:
    """Read records from the table. Returns a list of dicts. Can filter and limit results."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    _validate_table_name(table_name)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Table '{table_name}' does not exist in database")
        
        # Get column names so we can build proper dicts
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]
        
        query = f"SELECT * FROM {table_name}"
        params = []
        
        if filters:
            conditions = []
            for column, value in filters.items():
                _validate_column_name(column)
                if column not in columns:
                    raise ValueError(f"Column '{column}' does not exist in table")
                conditions.append(f"{column} = ?")
                params.append(value)
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        if limit is not None:
            if not isinstance(limit, int) or limit < 0:
                raise ValueError("Limit must be a non-negative integer")
            query += f" LIMIT {limit}"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Convert to list of dicts
        records = []
        for row in rows:
            record = dict(zip(columns, row))
            records.append(record)
        
        return records
    except sqlite3.Error as e:
        raise sqlite3.OperationalError(f"Error reading records: {e}")
    finally:
        conn.close()


def update_record(
    db_path: Union[str, Path],
    table_name: str,
    record_id: int,
    updates: Dict[str, Any]
) -> None:
    """Update a record by ID. Pass a dict with the fields you want to update."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    _validate_table_name(table_name)
    
    if not isinstance(record_id, int) or record_id < 1:
        raise ValueError("Record ID must be a positive integer")
    
    if not updates:
        raise ValueError("Updates dictionary cannot be empty")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Table '{table_name}' does not exist in database")
        
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]
        
        # Check if record exists
        cursor.execute(f"SELECT id FROM {table_name} WHERE id=?", (record_id,))
        if cursor.fetchone() is None:
            raise ValueError(f"Record with id={record_id} does not exist")
        
        set_clauses = []
        params = []
        
        for column, value in updates.items():
            _validate_column_name(column)
            if column not in columns:
                raise ValueError(f"Column '{column}' does not exist in table")
            if column == 'id':
                raise ValueError("Cannot update the 'id' column")
            
            set_clauses.append(f"{column} = ?")
            params.append(value)
        
        query = f"UPDATE {table_name} SET {', '.join(set_clauses)} WHERE id = ?"
        params.append(record_id)
        
        cursor.execute(query, params)
        
        if cursor.rowcount == 0:
            raise ValueError(f"Record with id={record_id} does not exist")
        
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        raise sqlite3.OperationalError(f"Error updating record: {e}")
    finally:
        conn.close()


def delete_record(
    db_path: Union[str, Path],
    table_name: str,
    record_id: int
) -> None:
    """Delete a record by ID."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    _validate_table_name(table_name)
    
    if not isinstance(record_id, int) or record_id < 1:
        raise ValueError("Record ID must be a positive integer")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Table '{table_name}' does not exist in database")
        
        query = f"DELETE FROM {table_name} WHERE id = ?"
        cursor.execute(query, (record_id,))
        
        if cursor.rowcount == 0:
            raise ValueError(f"Record with id={record_id} does not exist")
        
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        raise sqlite3.OperationalError(f"Error deleting record: {e}")
    finally:
        conn.close()


def count_records(
    db_path: Union[str, Path],
    table_name: str,
    filters: Optional[Dict[str, Any]] = None
) -> int:
    """Count records in the table. Can optionally filter before counting."""
    db_path_obj = Path(db_path)
    
    if not db_path_obj.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")
    
    _validate_table_name(table_name)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,)
        )
        if cursor.fetchone() is None:
            raise ValueError(f"Table '{table_name}' does not exist in database")
        
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]
        
        query = f"SELECT COUNT(*) FROM {table_name}"
        params = []
        
        if filters:
            conditions = []
            for column, value in filters.items():
                _validate_column_name(column)
                if column not in columns:
                    raise ValueError(f"Column '{column}' does not exist in table")
                conditions.append(f"{column} = ?")
                params.append(value)
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
        
        cursor.execute(query, params)
        count = cursor.fetchone()[0]
        
        return int(count)
    except sqlite3.Error as e:
        raise sqlite3.OperationalError(f"Error counting records: {e}")
    finally:
        conn.close()

