"""
Main entry point for the public health data analysis tool.

Supports both interactive CLI mode and demo mode. Handles command-line args
and coordinates all the data processing modules.
"""

import argparse
from typing import Optional
import pandas as pd

from src.data_loader import load_csv
from src.data_cleaner import clean_data
from src.data_filter import filter_data
from src.data_summary import summarize_data
from src.visualisation import plot_cases_over_time
from src.exporter import export_dataframe_to_csv
from src.logger import log_action
from src.cli import (
    display_main_menu,
    get_user_choice,
    handle_data_loading,
    handle_filtering,
    handle_summary,
    handle_visualization,
    handle_database_operations
)
from src.database import (
    create_database,
    save_to_database,
    read_from_database
)


def run_cli_mode():
    """Interactive CLI mode - shows menu and handles user input."""
    current_data: Optional[pd.DataFrame] = None
    default_db_path = "data/covid_database.db"
    default_table_name = "covid_data"
    
    log_action("Application started in CLI mode")
    
    while True:
        try:
            display_main_menu()
            choice = get_user_choice("Enter choice: ", ['0', '1', '2', '3', '4', '5'])
            
            if choice == '0':
                print("\nThank you for using the Public Health Data Analysis Tool!")
                log_action("Application exited from CLI mode")
                break
                
            elif choice == '1':
                loaded_data = handle_data_loading()
                if loaded_data is not None:
                    current_data = loaded_data
                    log_action("Data loaded successfully in CLI mode")
                    
            elif choice == '2':
                if current_data is None or current_data.empty:
                    print("Error: No data loaded. Please load data first (option 1).")
                else:
                    filtered_data = handle_filtering(current_data)
                    if filtered_data is not None:
                        current_data = filtered_data
                        log_action("Data filtered in CLI mode")
                        
            elif choice == '3':
                if current_data is None or current_data.empty:
                    print("Error: No data loaded. Please load data first (option 1).")
                else:
                    handle_summary(current_data)
                    log_action("Summary generated in CLI mode")
                    
            elif choice == '4':
                if current_data is None or current_data.empty:
                    print("Error: No data loaded. Please load data first (option 1).")
                else:
                    handle_visualization(current_data)
                    log_action("Visualization generated in CLI mode")
                    
            elif choice == '5':
                try:
                    from pathlib import Path
                    db_path_obj = Path(default_db_path)
                    if not db_path_obj.exists():
                        create_database(default_db_path, default_table_name)
                        log_action(f"Created database at {default_db_path}")
                    
                    handle_database_operations(default_db_path, default_table_name)
                    log_action("Database operations accessed in CLI mode")
                except Exception as e:
                    print(f"\nError accessing database operations: {e}")
                    log_action(f"Error in database operations: {e}")
                    
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting...")
            log_action("Application interrupted by user")
            break
        except EOFError:
            print("\n\nEnd of input. Exiting...")
            log_action("Application exited due to EOF")
            break
        except Exception as e:
            print(f"\nUnexpected error: {e}")
            log_action(f"Unexpected error in CLI mode: {e}")


def run_demo_mode():
    """Runs the original demo workflow - loads, cleans, filters, summarizes, and exports data."""
    try:
        log_action("Application started in demo mode")
        
        data_path = "data/raw/owid-covid-data.csv"
        raw_data = load_csv(data_path)
        log_action("Loaded public health data from CSV file")

        cleaned_data = clean_data(raw_data)
        log_action("Cleaned and validated the dataset")

        filtered_data = filter_data(
            cleaned_data,
            location="United States",
            start_date="2020-03-01",
            end_date="2020-06-30"
        )
        log_action("Applied filters: location=United States, date range=2020-03-01 to 2020-06-30")

        summary = summarize_data(filtered_data)
        log_action("Generated summary statistics for filtered data")

        plot_cases_over_time(filtered_data, "United States")
        log_action("Generated visualization of new cases over time")

        output_path = "data/processed/filtered_data.csv"
        export_dataframe_to_csv(filtered_data, output_path)
        log_action("Exported filtered data to CSV file")
        
        log_action("Demo mode workflow completed successfully")
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")
        log_action(f"File not found error in demo mode: {e}")
        raise
    except Exception as e:
        print(f"Error in demo mode: {e}")
        log_action(f"Error in demo mode: {e}")
        raise


def main():
    """Parses command-line args and runs in CLI mode (default) or demo mode (--demo flag)."""
    parser = argparse.ArgumentParser(description='Public Health Data Analysis Tool')
    parser.add_argument('--demo', action='store_true', help='Run in demo mode')
    
    args = parser.parse_args()
    
    if args.demo:
        run_demo_mode()
    else:
        run_cli_mode()


if __name__ == "__main__":
    main()
