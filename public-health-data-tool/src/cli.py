"""
CLI module for the public health data analysis tool.
Handles user interaction, menu display, and input validation.
"""

import os
from datetime import datetime
from typing import Any, List, Optional
from src.database import (
    create_record,
    read_records,
    update_record,
    delete_record,
    count_records,
    read_from_database
)
from src.data_loader import load_csv
from src.data_cleaner import clean_data
from src.data_filter import filter_data
from src.data_summary import summarize_data
from src.visualisation import plot_cases_over_time
import pandas as pd


def display_main_menu():
    """Prints the main menu with available options."""
    print("\n=== Main Menu ===")
    print("1. Load data")
    print("2. Filter data")
    print("3. Generate summary")
    print("4. Visualize data")
    print("5. Database operations")
    print("0. Exit")
    print()


def get_user_choice(prompt: str, valid_options: List[str]) -> str:
    """
    Gets user input and validates it against valid options.
    Keeps retrying until a valid option is entered.
    """
    if not valid_options:
        # Edge case: no valid options, just return whatever they type
        try:
            return input(prompt).strip()
        except (KeyboardInterrupt, EOFError):
            raise
    
    while True:
        try:
            user_input = input(prompt).strip()
            if user_input in valid_options:
                return user_input
            # Invalid input, just loop again
                
        except (KeyboardInterrupt, EOFError):
            raise
        except Exception:
            raise


def validate_input(value: str, input_type: str) -> Any:
    """
    Validates and converts input to the specified type.
    Supports 'integer', 'string', and 'date' types.
    """
    if input_type == "integer":
        try:
            return int(value)
        except ValueError:
            raise ValueError(f"Cannot convert '{value}' to integer")
        except TypeError:
            raise TypeError(f"Invalid type for integer conversion: {type(value)}")
    
    elif input_type == "string":
        return str(value)
    
    elif input_type == "date":
        try:
            return datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Cannot parse '{value}' as date (expected format: YYYY-MM-DD)")
        except TypeError:
            raise TypeError(f"Invalid type for date conversion: {type(value)}")
    
    else:
        raise NotImplementedError(f"Input type '{input_type}' is not supported")


def clear_screen():
    """Clears the terminal screen. Works on Windows and Unix systems."""
    try:
        if os.name == 'nt':
            os.system('cls')
        else:
            os.system('clear')
    except Exception:
        # If it fails, just continue - don't break the app
        pass


def handle_database_operations(db_path: str, table_name: str = "covid_data") -> None:
    """
    Displays database operations menu and handles user selection.
    
    Args:
        db_path: Path to the database file
        table_name: Name of the table to operate on (default: "covid_data")
    """
    while True:
        print("\n=== Database Operations Menu ===")
        print("1. Create record")
        print("2. Read records")
        print("3. Update record")
        print("4. Delete record")
        print("0. Back to main menu")
        print()
        
        choice = get_user_choice("Enter choice: ", ['0', '1', '2', '3', '4'])
        
        if choice == '0':
            break
        elif choice == '1':
            handle_create_record(db_path, table_name)
        elif choice == '2':
            handle_read_records(db_path, table_name)
        elif choice == '3':
            handle_update_record(db_path, table_name)
        elif choice == '4':
            handle_delete_record(db_path, table_name)


def handle_create_record(db_path: str, table_name: str = "covid_data") -> None:
    """
    Handles interactive creation of a new record in the database.
    
    Args:
        db_path: Path to the database file
        table_name: Name of the table to insert into
    """
    try:
        print("\n=== Create New Record ===")
        
        location = input("Enter location/country: ").strip()
        if not location:
            print("Error: Location cannot be empty")
            return
        
        date_str = input("Enter date (YYYY-MM-DD): ").strip()
        try:
            date_obj = validate_input(date_str, "date")
            date_str = date_obj.strftime("%Y-%m-%d")
        except (ValueError, TypeError) as e:
            print(f"Error: Invalid date format. {e}")
            return
        
        new_cases_str = input("Enter new cases: ").strip()
        try:
            new_cases = validate_input(new_cases_str, "integer")
        except (ValueError, TypeError) as e:
            print(f"Error: Invalid number for new cases. {e}")
            return
        
        total_cases_str = input("Enter total cases: ").strip()
        try:
            total_cases = validate_input(total_cases_str, "integer")
        except (ValueError, TypeError) as e:
            print(f"Error: Invalid number for total cases. {e}")
            return
        
        record = {
            'location': location,
            'date': date_str,
            'new_cases': new_cases,
            'total_cases': total_cases
        }
        
        record_id = create_record(db_path, table_name, record)
        print(f"\nSuccess! Record created with ID: {record_id}")
        
    except Exception as e:
        print(f"\nError creating record: {e}")


def handle_read_records(db_path: str, table_name: str = "covid_data") -> None:
    """
    Handles interactive reading of records from the database.
    
    Args:
        db_path: Path to the database file
        table_name: Name of the table to read from
    """
    try:
        print("\n=== Read Records ===")
        print("1. Read all records")
        print("2. Filter by location")
        print("0. Back")
        print()
        
        choice = get_user_choice("Enter choice: ", ['0', '1', '2'])
        
        filters = None
        if choice == '2':
            location = input("Enter location to filter by: ").strip()
            if location:
                filters = {'location': location}
        elif choice == '0':
            return
        
        records = read_records(db_path, table_name, filters=filters)
        
        if not records:
            print("\nNo records found.")
        else:
            print(f"\nFound {len(records)} record(s):")
            print("-" * 80)
            for record in records:
                print(f"ID: {record.get('id', 'N/A')}, "
                      f"Location: {record.get('location', 'N/A')}, "
                      f"Date: {record.get('date', 'N/A')}, "
                      f"New Cases: {record.get('new_cases', 'N/A')}, "
                      f"Total Cases: {record.get('total_cases', 'N/A')}")
            print("-" * 80)
        
    except Exception as e:
        print(f"\nError reading records: {e}")


def handle_update_record(db_path: str, table_name: str = "covid_data") -> None:
    """
    Handles interactive updating of a record in the database.
    
    Args:
        db_path: Path to the database file
        table_name: Name of the table to update
    """
    try:
        print("\n=== Update Record ===")
        
        # First, show available records
        records = read_records(db_path, table_name)
        if not records:
            print("No records found in database.")
            return
        
        print("\nAvailable records:")
        for record in records:
            print(f"ID: {record.get('id')}, "
                  f"Location: {record.get('location')}, "
                  f"Date: {record.get('date')}, "
                  f"New Cases: {record.get('new_cases')}, "
                  f"Total Cases: {record.get('total_cases')}")
        
        record_id_str = input("\nEnter record ID to update: ").strip()
        try:
            record_id = validate_input(record_id_str, "integer")
        except (ValueError, TypeError) as e:
            print(f"Error: Invalid record ID. {e}")
            return
        
        # Check if record exists
        existing_records = read_records(db_path, table_name, filters={'id': record_id})
        if not existing_records:
            print(f"Error: Record with ID {record_id} not found.")
            return
        
        existing_record = existing_records[0]
        print(f"\nCurrent values:")
        print(f"Location: {existing_record.get('location')}")
        print(f"Date: {existing_record.get('date')}")
        print(f"New Cases: {existing_record.get('new_cases')}")
        print(f"Total Cases: {existing_record.get('total_cases')}")
        
        print("\nEnter new values (press Enter to keep current value):")
        
        updates = {}
        
        new_location = input(f"Location [{existing_record.get('location')}]: ").strip()
        if new_location:
            updates['location'] = new_location
        
        new_date_str = input(f"Date (YYYY-MM-DD) [{existing_record.get('date')}]: ").strip()
        if new_date_str:
            try:
                date_obj = validate_input(new_date_str, "date")
                updates['date'] = date_obj.strftime("%Y-%m-%d")
            except (ValueError, TypeError) as e:
                print(f"Error: Invalid date format. {e}")
                return
        
        new_cases_str = input(f"New Cases [{existing_record.get('new_cases')}]: ").strip()
        if new_cases_str:
            try:
                updates['new_cases'] = validate_input(new_cases_str, "integer")
            except (ValueError, TypeError) as e:
                print(f"Error: Invalid number for new cases. {e}")
                return
        
        total_cases_str = input(f"Total Cases [{existing_record.get('total_cases')}]: ").strip()
        if total_cases_str:
            try:
                updates['total_cases'] = validate_input(total_cases_str, "integer")
            except (ValueError, TypeError) as e:
                print(f"Error: Invalid number for total cases. {e}")
                return
        
        if not updates:
            print("No changes made.")
            return
        
        update_record(db_path, table_name, record_id, updates)
        print(f"\nSuccess! Record {record_id} updated.")
        
    except Exception as e:
        print(f"\nError updating record: {e}")


def handle_delete_record(db_path: str, table_name: str = "covid_data") -> None:
    """
    Handles interactive deletion of a record from the database.
    
    Args:
        db_path: Path to the database file
        table_name: Name of the table to delete from
    """
    try:
        print("\n=== Delete Record ===")
        
        # First, show available records
        records = read_records(db_path, table_name)
        if not records:
            print("No records found in database.")
            return
        
        print("\nAvailable records:")
        for record in records:
            print(f"ID: {record.get('id')}, "
                  f"Location: {record.get('location')}, "
                  f"Date: {record.get('date')}, "
                  f"New Cases: {record.get('new_cases')}, "
                  f"Total Cases: {record.get('total_cases')}")
        
        record_id_str = input("\nEnter record ID to delete: ").strip()
        try:
            record_id = validate_input(record_id_str, "integer")
        except (ValueError, TypeError) as e:
            print(f"Error: Invalid record ID. {e}")
            return
        
        # Check if record exists
        existing_records = read_records(db_path, table_name, filters={'id': record_id})
        if not existing_records:
            print(f"Error: Record with ID {record_id} not found.")
            return
        
        record_to_delete = existing_records[0]
        print(f"\nRecord to delete:")
        print(f"ID: {record_to_delete.get('id')}, "
              f"Location: {record_to_delete.get('location')}, "
              f"Date: {record_to_delete.get('date')}, "
              f"New Cases: {record_to_delete.get('new_cases')}, "
              f"Total Cases: {record_to_delete.get('total_cases')}")
        
        confirm = input("\nAre you sure you want to delete this record? (y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            delete_record(db_path, table_name, record_id)
            print(f"\nSuccess! Record {record_id} deleted.")
        else:
            print("Deletion cancelled.")
        
    except Exception as e:
        print(f"\nError deleting record: {e}")


def handle_data_loading() -> Optional[pd.DataFrame]:
    """
    Handles interactive data loading from CSV or database.
    
    Returns:
        Optional[pd.DataFrame]: Loaded and cleaned DataFrame, or None if loading failed.
    """
    try:
        print("\n=== Load Data ===")
        print("1. Load from CSV file")
        print("2. Load from database")
        print("0. Back to main menu")
        print()
        
        choice = get_user_choice("Enter choice: ", ['0', '1', '2'])
        
        if choice == '0':
            return None
        elif choice == '1':
            filepath = input("Enter CSV file path: ").strip()
            if not filepath:
                print("Error: File path cannot be empty")
                return None
            
            try:
                raw_data = load_csv(filepath)
                cleaned_data = clean_data(raw_data)
                print(f"\nSuccess! Loaded {len(cleaned_data)} records from CSV file.")
                return cleaned_data
            except FileNotFoundError as e:
                print(f"Error: File not found - {e}")
                return None
            except Exception as e:
                print(f"Error loading CSV file: {e}")
                return None
                
        elif choice == '2':
            db_path = input("Enter database path: ").strip()
            if not db_path:
                print("Error: Database path cannot be empty")
                return None
            
            table_name = input("Enter table name (default: covid_data): ").strip()
            if not table_name:
                table_name = "covid_data"
            
            try:
                data = read_from_database(db_path, table_name)
                print(f"\nSuccess! Loaded {len(data)} records from database.")
                return data
            except FileNotFoundError as e:
                print(f"Error: Database file not found - {e}")
                return None
            except Exception as e:
                print(f"Error loading from database: {e}")
                return None
        
    except Exception as e:
        print(f"\nError in data loading: {e}")
        return None


def handle_filtering(df: pd.DataFrame) -> Optional[pd.DataFrame]:
    """
    Handles interactive data filtering.
    
    Args:
        df: The DataFrame to filter.
    
    Returns:
        Optional[pd.DataFrame]: Filtered DataFrame, or None if filtering failed.
    """
    if df is None or df.empty:
        print("Error: No data available to filter. Please load data first.")
        return None
    
    try:
        print("\n=== Filter Data ===")
        
        # Get location filter
        location = input("Enter location to filter by (or press Enter to skip): ").strip()
        location_filter = location if location else None
        
        # Get date range filters
        start_date_str = input("Enter start date (YYYY-MM-DD) or press Enter to skip: ").strip()
        start_date = None
        if start_date_str:
            try:
                start_date = validate_input(start_date_str, "date")
                start_date = start_date.strftime("%Y-%m-%d")
            except (ValueError, TypeError) as e:
                print(f"Error: Invalid start date format. {e}")
                return None
        
        end_date_str = input("Enter end date (YYYY-MM-DD) or press Enter to skip: ").strip()
        end_date = None
        if end_date_str:
            try:
                end_date = validate_input(end_date_str, "date")
                end_date = end_date.strftime("%Y-%m-%d")
            except (ValueError, TypeError) as e:
                print(f"Error: Invalid end date format. {e}")
                return None
        
        # Apply filters
        filtered_data = filter_data(df, location=location_filter, start_date=start_date, end_date=end_date)
        
        print(f"\nFilter applied! {len(filtered_data)} records match the criteria.")
        return filtered_data
        
    except Exception as e:
        print(f"\nError filtering data: {e}")
        return None


def handle_summary(df: pd.DataFrame) -> None:
    """
    Handles interactive data summary generation and display.
    
    Args:
        df: The DataFrame to summarize.
    """
    if df is None or df.empty:
        print("Error: No data available to summarize. Please load data first.")
        return
    
    try:
        print("\n=== Generate Summary ===")
        
        # Generate summary
        summary = summarize_data(df)
        
        # Display summary
        display_summary_results(summary)
        
    except Exception as e:
        print(f"\nError generating summary: {e}")


def display_summary_results(summary: dict) -> None:
    """
    Displays summary results in a readable format.
    
    Args:
        summary: Dictionary containing 'overall' and 'by_location' keys.
    """
    try:
        print("\n=== Summary Statistics ===")
        
        # Display overall statistics
        overall = summary.get('overall', {})
        print("\nOverall Statistics:")
        print(f"  Mean: {overall.get('mean', 'N/A')}")
        print(f"  Min: {overall.get('min', 'N/A')}")
        print(f"  Max: {overall.get('max', 'N/A')}")
        print(f"  Count: {overall.get('count', 'N/A')}")
        
        # Display by location statistics
        by_location = summary.get('by_location', pd.DataFrame())
        if not by_location.empty:
            print("\nStatistics by Location:")
            display_summary_table(by_location)
        else:
            print("\nNo location-specific statistics available.")
            
    except Exception as e:
        print(f"\nError displaying summary: {e}")


def display_summary_table(summary_df: pd.DataFrame) -> None:
    """
    Displays a summary DataFrame as a formatted table.
    
    Args:
        summary_df: DataFrame containing summary statistics to display.
    """
    if summary_df is None or summary_df.empty:
        print("No data to display in table.")
        return
    
    try:
        # Convert DataFrame to string representation
        print("\n" + summary_df.to_string(index=False))
        
    except Exception as e:
        print(f"\nError displaying table: {e}")


def handle_visualization(df: pd.DataFrame) -> None:
    """
    Handles interactive visualization selection and generation.
    
    Args:
        df: The DataFrame to visualize.
    """
    if df is None or df.empty:
        print("Error: No data available to visualize. Please load data first.")
        return
    
    try:
        print("\n=== Visualize Data ===")
        print("1. Plot cases over time")
        print("0. Back to main menu")
        print()
        
        choice = get_user_choice("Enter choice: ", ['0', '1'])
        
        if choice == '0':
            return
        elif choice == '1':
            # Get location for the plot
            location = input("Enter location name: ").strip()
            if not location:
                print("Error: Location cannot be empty")
                return
            
            try:
                plot_cases_over_time(df, location)
                print("\nChart generated successfully!")
            except Exception as e:
                print(f"\nError generating chart: {e}")
        
    except Exception as e:
        print(f"\nError in visualization: {e}")

