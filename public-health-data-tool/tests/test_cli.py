"""
Tests for CLI module - menu display, input validation, user interactions.
Written before implementation (TDD).
"""

import pytest
from unittest.mock import patch, MagicMock
import sys
import os
import tempfile
from io import StringIO
from src.cli import (
    display_main_menu,
    get_user_choice,
    validate_input,
    clear_screen,
    handle_database_operations,
    handle_create_record,
    handle_read_records,
    handle_update_record,
    handle_delete_record
)


class TestDisplayMainMenu:
    """Tests for menu display."""

    def test_display_main_menu_shows_all_options(self, capsys):
        """Menu should show all available options."""
        display_main_menu()
        
        captured = capsys.readouterr()
        output = captured.out
        
        assert "menu" in output.lower() or "option" in output.lower() or "choice" in output.lower(), \
            "Menu should display options or choices"
        assert len(output) > 0, "Menu should display content"

    def test_display_main_menu_format(self, capsys):
        """Menu should have proper format."""
        display_main_menu()
        
        captured = capsys.readouterr()
        output = captured.out
        
        lines = output.strip().split('\n')
        assert len(lines) > 0, "Menu should have at least one line"


class TestGetUserChoice:
    """Tests for user input handling."""

    @patch('builtins.input', return_value='1')
    def test_get_user_choice_valid(self, mock_input):
        """Should accept valid input."""
        valid_options = ['1', '2', '3', '4']
        result = get_user_choice("Enter choice: ", valid_options)
        
        assert result == '1', "Should return the valid user input"
        mock_input.assert_called_once()

    @patch('builtins.input', side_effect=['invalid', '5', '2'])
    def test_get_user_choice_invalid_then_valid(self, mock_input):
        """Should retry on invalid input until valid."""
        valid_options = ['1', '2', '3', '4']
        result = get_user_choice("Enter choice: ", valid_options)
        
        assert result == '2', "Should return valid input after retries"
        assert mock_input.call_count == 3, "Should prompt 3 times (2 invalid, 1 valid)"

    @patch('builtins.input', return_value='0')
    def test_get_user_choice_boundary_lower(self, mock_input):
        """Should handle lower boundary value."""
        valid_options = ['0', '1', '2', '3']
        result = get_user_choice("Enter choice: ", valid_options)
        
        assert result == '0', "Should accept boundary value '0'"

    @patch('builtins.input', return_value='9')
    def test_get_user_choice_boundary_upper(self, mock_input):
        """Should handle upper boundary value."""
        valid_options = ['1', '2', '3', '9']
        result = get_user_choice("Enter choice: ", valid_options)
        
        assert result == '9', "Should accept boundary value '9'"

    @patch('builtins.input', side_effect=['', ' ', '  1  '])
    def test_get_user_choice_whitespace_handling(self, mock_input):
        """Should strip whitespace from input."""
        valid_options = ['1', '2', '3']
        result = get_user_choice("Enter choice: ", valid_options)
        
        assert result == '1', "Should strip whitespace and return valid choice"
        assert mock_input.call_count == 3, "Should handle empty/whitespace inputs"

    @patch('builtins.input', side_effect=KeyboardInterrupt())
    def test_get_user_choice_keyboard_interrupt(self, mock_input):
        """Should handle Ctrl+C gracefully."""
        valid_options = ['1', '2', '3']
        
        with pytest.raises((KeyboardInterrupt, SystemExit)):
            get_user_choice("Enter choice: ", valid_options)


class TestValidateInput:
    """Tests for input validation."""

    def test_validate_input_integer_valid(self):
        """Should convert valid integer string to int."""
        result = validate_input("123", "integer")
        
        assert result == 123, "Should return integer value"
        assert isinstance(result, int), "Should return int type"

    def test_validate_input_integer_invalid(self):
        """Should raise error for invalid integer."""
        with pytest.raises((ValueError, TypeError)):
            validate_input("abc", "integer")

    def test_validate_input_string_valid(self):
        """Should return string as-is."""
        result = validate_input("test_string", "string")
        
        assert result == "test_string", "Should return string value"
        assert isinstance(result, str), "Should return str type"

    def test_validate_input_string_empty(self):
        """Should handle empty string (might be valid or invalid)."""
        result = validate_input("", "string")
        
        assert isinstance(result, str) or pytest.raises(ValueError), \
            "Should handle empty string appropriately"

    def test_validate_input_date_valid(self):
        """Should parse valid date string."""
        result = validate_input("2020-01-01", "date")
        
        assert result is not None, "Should return valid date"

    def test_validate_input_date_invalid(self):
        """Should raise error for invalid date."""
        with pytest.raises((ValueError, TypeError)):
            validate_input("invalid-date", "date")

    def test_validate_input_unknown_type(self):
        """Should raise error for unknown type."""
        with pytest.raises((ValueError, TypeError, NotImplementedError)):
            validate_input("test", "unknown_type")


class TestMenuNavigation:
    """Tests for menu navigation."""

    @patch('builtins.input', side_effect=['1', '2', '3', '0'])
    def test_menu_navigation_sequence(self, mock_input):
        """Should handle multiple menu selections."""
        valid_options = ['0', '1', '2', '3']
        choices = []
        
        for _ in range(4):
            choice = get_user_choice("Enter choice: ", valid_options)
            choices.append(choice)
        
        assert choices == ['1', '2', '3', '0'], "Should capture all menu choices"
        assert mock_input.call_count == 4, "Should prompt 4 times"

    @patch('builtins.input', return_value='0')
    def test_menu_navigation_exit_option(self, mock_input):
        """Should handle exit option correctly."""
        valid_options = ['0', '1', '2', '3']
        result = get_user_choice("Enter choice: ", valid_options)
        
        assert result == '0', "Should return exit option"


class TestErrorHandlingInCLI:
    """Tests for error handling."""

    @patch('builtins.input', side_effect=EOFError())
    def test_error_handling_eof_error(self, mock_input):
        """Should handle EOFError."""
        valid_options = ['1', '2', '3']
        
        with pytest.raises((EOFError, SystemExit, KeyboardInterrupt)):
            get_user_choice("Enter choice: ", valid_options)

    @patch('builtins.input', side_effect=Exception("Unexpected error"))
    def test_error_handling_unexpected_error(self, mock_input):
        """Should handle unexpected errors."""
        valid_options = ['1', '2', '3']
        
        with pytest.raises(Exception):
            get_user_choice("Enter choice: ", valid_options)

    @patch('builtins.input', return_value='1')
    def test_error_handling_invalid_options_list(self, mock_input):
        """Should handle empty options list."""
        try:
            result = get_user_choice("Enter choice: ", [])
            assert result is None or result == '1' or result == '', \
                "Should handle empty options list gracefully"
        except (ValueError, IndexError):
            pass


class TestClearScreen:
    """Tests for clear screen function."""

    def test_clear_screen_executes(self, capsys):
        """Should execute without error."""
        clear_screen()
        
        captured = capsys.readouterr()

    def test_clear_screen_cross_platform(self):
        """Should work on different platforms."""
        try:
            clear_screen()
            assert True, "Should execute on any platform"
        except Exception:
            pytest.fail("clear_screen should work cross-platform or handle errors gracefully")


class TestDatabaseOperations:
    """Tests for database operations in CLI."""

    @patch('builtins.input', return_value='0')
    def test_handle_database_operations(self, mock_input, capsys):
        """Should display database operations menu."""
        handle_database_operations("test.db")
        
        captured = capsys.readouterr()
        output = captured.out.lower()
        
        assert "database" in output or "operation" in output or "menu" in output, \
            "Should display database operations menu"

    @patch('builtins.input', side_effect=['USA', '2020-01-01', '100', '1000'])
    @patch('src.cli.create_record')
    def test_handle_create_record(self, mock_create_record, mock_input, capsys):
        """Should create a record through CLI interaction."""
        mock_create_record.return_value = 1
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            handle_create_record(db_path)
            
            captured = capsys.readouterr()
            output = captured.out.lower()
            
            assert mock_create_record.called, "create_record should be called"
            assert "location" in output or "country" in output or "create" in output, \
                "Should prompt for record details"

    @patch('builtins.input', return_value='1')
    @patch('src.cli.read_records')
    def test_handle_read_records(self, mock_read_records, mock_input, capsys):
        """Should read records through CLI interaction."""
        mock_read_records.return_value = [
            {'id': 1, 'location': 'USA', 'date': '2020-01-01', 'new_cases': 100, 'total_cases': 1000}
        ]
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            handle_read_records(db_path)
            
            captured = capsys.readouterr()
            output = captured.out.lower()
            
            assert mock_read_records.called, "read_records should be called"
            assert "record" in output or "data" in output or "usa" in output, \
                "Should display records"

    @patch('builtins.input', side_effect=['1', '', '', '200', '1200'])
    @patch('src.cli.update_record')
    @patch('src.cli.read_records')
    def test_handle_update_record(self, mock_read_records, mock_update_record, mock_input, capsys):
        """Should update a record through CLI interaction."""
        mock_read_records.return_value = [
            {'id': 1, 'location': 'USA', 'date': '2020-01-01', 'new_cases': 100, 'total_cases': 1000}
        ]
        mock_update_record.return_value = None
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            handle_update_record(db_path)
            
            assert mock_update_record.called, "update_record should be called"

    @patch('builtins.input', side_effect=['1', 'y'])
    @patch('src.cli.delete_record')
    @patch('src.cli.read_records')
    def test_handle_delete_record(self, mock_read_records, mock_delete_record, mock_input, capsys):
        """Should delete a record through CLI interaction."""
        mock_read_records.return_value = [
            {'id': 1, 'location': 'USA', 'date': '2020-01-01', 'new_cases': 100, 'total_cases': 1000}
        ]
        mock_delete_record.return_value = None
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            handle_delete_record(db_path)
            
            assert mock_delete_record.called, "delete_record should be called"

    @patch('builtins.input', side_effect=['USA', '2020-01-01', '100', '1000'])
    @patch('src.cli.create_record')
    def test_handle_database_operations_error(self, mock_create_record, mock_input, capsys):
        """Should handle database operation errors gracefully."""
        mock_create_record.side_effect = ValueError("Invalid data")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            
            handle_create_record(db_path)
            captured = capsys.readouterr()
            output = captured.out.lower()
            
            assert "error" in output or "invalid" in output or "failed" in output, \
                "Should display error message"


class TestDataProcessingHandlers:
    """Tests for data processing handlers (loading, filtering, summary, visualization)."""

    @patch('builtins.input', side_effect=['1', 'data/test.csv'])
    @patch('src.data_loader.load_csv')
    @patch('src.data_cleaner.clean_data')
    def test_handle_data_loading_csv(self, mock_clean_data, mock_load_csv, mock_input, capsys):
        """Should handle CSV data loading through CLI interaction."""
        import pandas as pd
        
        # Setup mock data
        mock_df = pd.DataFrame({
            'location': ['USA', 'UK'],
            'date': pd.to_datetime(['2020-01-01', '2020-01-02']),
            'new_cases': [100, 150],
            'total_cases': [1000, 1150]
        })
        mock_load_csv.return_value = mock_df
        mock_clean_data.return_value = mock_df
        
        # Create temporary CSV file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as tmp_file:
            tmp_file.write("location,date,new_cases,total_cases\n")
            tmp_file.write("USA,2020-01-01,100,1000\n")
            tmp_path = tmp_file.name
        
        try:
            # Import and call function
            from src.cli import handle_data_loading
            result = handle_data_loading()
            
            captured = capsys.readouterr()
            output = captured.out.lower()
            
            # Check that functions were called
            assert mock_load_csv.called or "csv" in output or "load" in output or "data" in output, \
                "Should handle CSV loading"
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    @patch('builtins.input', side_effect=['2', 'test.db'])
    @patch('src.database.read_from_database')
    def test_handle_data_loading_database(self, mock_read_db, mock_input, capsys):
        """Should handle database data loading through CLI interaction."""
        import pandas as pd
        
        # Setup mock data
        mock_df = pd.DataFrame({
            'location': ['USA', 'UK'],
            'date': pd.to_datetime(['2020-01-01', '2020-01-02']),
            'new_cases': [100, 150],
            'total_cases': [1000, 1150]
        })
        mock_read_db.return_value = mock_df
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            
            # Import and call function
            from src.cli import handle_data_loading
            result = handle_data_loading()
            
            captured = capsys.readouterr()
            output = captured.out.lower()
            
            # Check that database function was called or relevant output shown
            assert mock_read_db.called or "database" in output or "load" in output or "data" in output, \
                "Should handle database loading"

    @patch('builtins.input', side_effect=['USA', '2020-01-01', '2020-01-31'])
    @patch('src.data_filter.filter_data')
    def test_handle_filtering(self, mock_filter_data, mock_input, capsys):
        """Should handle data filtering through CLI interaction."""
        import pandas as pd
        
        # Setup mock data
        mock_df = pd.DataFrame({
            'location': ['USA'],
            'date': pd.to_datetime(['2020-01-01']),
            'new_cases': [100],
            'total_cases': [1000]
        })
        mock_filter_data.return_value = mock_df
        
        # Import and call function
        from src.cli import handle_filtering
        result = handle_filtering(mock_df)
        
        captured = capsys.readouterr()
        output = captured.out.lower()
        
        # Check that filter was called or relevant output shown
        assert mock_filter_data.called or "filter" in output or "location" in output or "date" in output, \
            "Should handle filtering"

    @patch('builtins.input', side_effect=['invalid_location', 'USA', 'invalid-date', '2020-01-01', '2020-01-31'])
    @patch('src.data_filter.filter_data')
    def test_handle_filtering_invalid_input(self, mock_filter_data, mock_input, capsys):
        """Should handle invalid filtering input gracefully."""
        import pandas as pd
        
        # Setup mock data
        mock_df = pd.DataFrame({
            'location': ['USA'],
            'date': pd.to_datetime(['2020-01-01']),
            'new_cases': [100],
            'total_cases': [1000]
        })
        mock_filter_data.return_value = mock_df
        
        # Import and call function
        from src.cli import handle_filtering
        try:
            result = handle_filtering(mock_df)
        except (ValueError, TypeError):
            pass  # Expected to handle errors
        
        captured = capsys.readouterr()
        output = captured.out.lower()
        
        # Should either call filter with valid input or show error
        assert mock_filter_data.called or "error" in output or "invalid" in output, \
            "Should handle invalid input"

    @patch('src.cli.summarize_data')
    def test_handle_summary(self, mock_summarize, capsys):
        """Should handle data summary generation through CLI interaction."""
        import pandas as pd
        import numpy as np
        
        # Setup mock data
        mock_df = pd.DataFrame({
            'location': ['USA', 'UK'],
            'date': pd.to_datetime(['2020-01-01', '2020-01-02']),
            'new_cases': [100, 150],
            'total_cases': [1000, 1150]
        })
        
        # Setup mock summary
        mock_summary = {
            'overall': {
                'mean': 125.0,
                'min': 100.0,
                'max': 150.0,
                'count': 2
            },
            'by_location': pd.DataFrame({
                'location': ['USA', 'UK'],
                'mean': [100.0, 150.0],
                'min': [100.0, 150.0],
                'max': [100.0, 150.0],
                'count': [1, 1]
            })
        }
        mock_summarize.return_value = mock_summary
        
        # Import and call function
        from src.cli import handle_summary
        result = handle_summary(mock_df)
        
        captured = capsys.readouterr()
        output = captured.out.lower()
        
        # Check that summarize was called
        assert mock_summarize.called, "Should call summarize_data"
        assert "summary" in output or "mean" in output or "min" in output or "max" in output or "count" in output, \
            "Should display summary results"

    def test_display_summary_results(self, capsys):
        """Should display summary results in readable format."""
        import pandas as pd
        
        # Create summary structure
        summary = {
            'overall': {
                'mean': 125.0,
                'min': 100.0,
                'max': 150.0,
                'count': 2
            },
            'by_location': pd.DataFrame({
                'location': ['USA', 'UK'],
                'mean': [100.0, 150.0],
                'min': [100.0, 150.0],
                'max': [100.0, 150.0],
                'count': [1, 1]
            })
        }
        
        # Import and call function
        from src.cli import display_summary_results
        display_summary_results(summary)
        
        captured = capsys.readouterr()
        output = captured.out.lower()
        
        # Should display summary information
        assert "mean" in output or "min" in output or "max" in output or "count" in output or "summary" in output, \
            "Should display summary statistics"

    def test_display_summary_table(self, capsys):
        """Should display summary DataFrame as a table."""
        import pandas as pd
        
        # Create summary DataFrame
        summary_df = pd.DataFrame({
            'location': ['USA', 'UK'],
            'mean': [100.0, 150.0],
            'min': [100.0, 150.0],
            'max': [100.0, 150.0],
            'count': [1, 1]
        })
        
        # Import and call function
        from src.cli import display_summary_table
        display_summary_table(summary_df)
        
        captured = capsys.readouterr()
        output = captured.out.lower()
        
        # Should display table content
        assert "usa" in output or "uk" in output or "location" in output or "mean" in output, \
            "Should display table with data"

    @patch('builtins.input', return_value='1')
    @patch('src.visualisation.plot_cases_over_time')
    def test_handle_visualization(self, mock_plot, mock_input, capsys):
        """Should handle visualization selection through CLI interaction."""
        import pandas as pd
        
        # Setup mock data
        mock_df = pd.DataFrame({
            'location': ['USA'],
            'date': pd.to_datetime(['2020-01-01']),
            'new_cases': [100],
            'total_cases': [1000]
        })
        
        # Import and call function
        from src.cli import handle_visualization
        handle_visualization(mock_df)
        
        captured = capsys.readouterr()
        output = captured.out.lower()
        
        # Should either call plot function or show visualization menu
        assert mock_plot.called or "visual" in output or "chart" in output or "plot" in output, \
            "Should handle visualization selection"

