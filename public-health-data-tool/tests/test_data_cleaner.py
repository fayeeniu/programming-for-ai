"""
Test module for data_cleaner.py

Tests the clean_data function to ensure it correctly cleans DataFrames
and handles various edge cases.
"""

import pytest
import pandas as pd
from datetime import datetime
from src.data_cleaner import clean_data, normalize_country_names


class TestCleanData:
    """Test cases for the clean_data function."""

    def test_clean_valid_dataframe(self):
        """Test successfully cleaning a valid DataFrame with all required columns."""
        # Create a valid DataFrame with all required columns
        df = pd.DataFrame({
            'location': ['USA', 'UK', 'Canada'],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03'],
            'new_cases': [100, 150, 200],
            'total_cases': [1000, 1150, 1350]
        })

        result = clean_data(df)

        # Assertions
        assert isinstance(result, pd.DataFrame), "Result should be a pandas DataFrame"
        assert len(result) == 3, "All rows should be preserved"
        assert 'location' in result.columns, "location column should be present"
        assert 'date' in result.columns, "date column should be present"
        assert 'new_cases' in result.columns, "new_cases column should be present"
        assert 'total_cases' in result.columns, "total_cases column should be present"
        # Check that date column is converted to datetime
        assert pd.api.types.is_datetime64_any_dtype(result['date']), \
            "date column should be converted to datetime"

    def test_missing_required_column_raises_error(self):
        """Test that missing required columns raise ValueError."""
        # Missing 'location' column
        df_missing_location = pd.DataFrame({
            'date': ['2020-01-01'],
            'new_cases': [100],
            'total_cases': [1000]
        })

        with pytest.raises(ValueError, match="Required column.*missing"):
            clean_data(df_missing_location)

        # Missing 'date' column
        df_missing_date = pd.DataFrame({
            'location': ['USA'],
            'new_cases': [100],
            'total_cases': [1000]
        })

        with pytest.raises(ValueError, match="Required column.*missing"):
            clean_data(df_missing_date)

        # Missing 'new_cases' column
        df_missing_new_cases = pd.DataFrame({
            'location': ['USA'],
            'date': ['2020-01-01'],
            'total_cases': [1000]
        })

        with pytest.raises(ValueError, match="Required column.*missing"):
            clean_data(df_missing_new_cases)

        # Missing 'total_cases' column
        df_missing_total_cases = pd.DataFrame({
            'location': ['USA'],
            'date': ['2020-01-01'],
            'new_cases': [100]
        })

        with pytest.raises(ValueError, match="Required column.*missing"):
            clean_data(df_missing_total_cases)

    def test_remove_rows_with_missing_new_cases(self):
        """Test that rows with missing new_cases values are removed."""
        df = pd.DataFrame({
            'location': ['USA', 'UK', 'Canada', 'France'],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04'],
            'new_cases': [100, None, 200, pd.NA],
            'total_cases': [1000, 1150, 1350, 1500]
        })

        result = clean_data(df)

        # Should have 2 rows (USA with new_cases=100 and Canada with new_cases=200)
        # Rows with None and pd.NA in new_cases should be removed
        assert len(result) == 2, "Rows with missing new_cases should be removed"
        assert result.iloc[0]['location'] == 'USA', "Valid row with new_cases=100 should remain"
        assert result.iloc[0]['new_cases'] == 100, "Valid new_cases value should be preserved"
        assert result.iloc[1]['location'] == 'Canada', "Valid row with new_cases=200 should remain"
        assert result.iloc[1]['new_cases'] == 200, "Valid new_cases value should be preserved"

    def test_process_date_column(self):
        """Test that the date column is correctly processed for time-based operations."""
        df = pd.DataFrame({
            'location': ['USA', 'UK'],
            'date': ['2020-01-01', '2020-12-31'],
            'new_cases': [100, 200],
            'total_cases': [1000, 2000]
        })

        result = clean_data(df)

        # Check date column is datetime type
        assert pd.api.types.is_datetime64_any_dtype(result['date']), \
            "date column should be datetime type"

        # Check that dates are correctly parsed
        assert isinstance(result.iloc[0]['date'], pd.Timestamp), \
            "Date values should be Timestamp objects"
        assert result.iloc[0]['date'] == pd.Timestamp('2020-01-01'), \
            "First date should be correctly parsed"
        assert result.iloc[1]['date'] == pd.Timestamp('2020-12-31'), \
            "Second date should be correctly parsed"

    def test_clean_data_with_extra_columns(self):
        """Test that extra columns are preserved after cleaning."""
        df = pd.DataFrame({
            'location': ['USA', 'UK'],
            'date': ['2020-01-01', '2020-01-02'],
            'new_cases': [100, 150],
            'total_cases': [1000, 1150],
            'extra_column': ['extra1', 'extra2'],
            'another_column': [1, 2]
        })

        result = clean_data(df)

        # All columns should be present
        assert 'location' in result.columns
        assert 'date' in result.columns
        assert 'new_cases' in result.columns
        assert 'total_cases' in result.columns
        assert 'extra_column' in result.columns, "Extra columns should be preserved"
        assert 'another_column' in result.columns, "Extra columns should be preserved"
        assert len(result) == 2, "All rows should be preserved"

    def test_clean_empty_dataframe(self):
        """Test cleaning an empty DataFrame with required columns."""
        df = pd.DataFrame(columns=['location', 'date', 'new_cases', 'total_cases'])

        result = clean_data(df)

        assert isinstance(result, pd.DataFrame), "Result should be a DataFrame"
        assert len(result) == 0, "Empty DataFrame should remain empty"
        assert list(result.columns) == ['location', 'date', 'new_cases', 'total_cases'], \
            "Columns should be preserved"

    def test_clean_data_preserves_valid_data(self):
        """Test that valid data is preserved correctly after cleaning."""
        df = pd.DataFrame({
            'location': ['USA', 'UK', 'Canada'],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03'],
            'new_cases': [100, 150, 200],
            'total_cases': [1000, 1150, 1350]
        })

        result = clean_data(df)

        # Check that data values are preserved
        assert result.iloc[0]['location'] == 'USA'
        assert result.iloc[0]['new_cases'] == 100
        assert result.iloc[0]['total_cases'] == 1000
        assert result.iloc[1]['location'] == 'UK'
        assert result.iloc[1]['new_cases'] == 150
        assert result.iloc[2]['location'] == 'Canada'
        assert result.iloc[2]['new_cases'] == 200


class TestNormalizeCountryNames:
    """Tests for normalize_country_names function."""

    def test_normalize_country_names(self):
        """Basic normalization test - USA and UK variants should match."""
        df = pd.DataFrame({
            'location': ['USA', 'United States', 'UK', 'United Kingdom'],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04'],
            'new_cases': [100, 150, 200, 250],
            'total_cases': [1000, 1150, 1350, 1600]
        })
        
        result = normalize_country_names(df, column='location')
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 4
        # Check USA variants normalize to same value
        usa_locations = result[result['location'].isin(['USA', 'United States'])]['location'].unique()
        assert len(usa_locations) == 1
        assert usa_locations[0] == 'United States'
        # Check UK variants normalize to same value
        uk_locations = result[result['location'].isin(['UK', 'United Kingdom'])]['location'].unique()
        assert len(uk_locations) == 1
        assert uk_locations[0] == 'United Kingdom'

    def test_normalize_country_names_case_insensitive(self):
        """Case shouldn't matter - usa, USA, UsA should all normalize the same."""
        df = pd.DataFrame({
            'location': ['usa', 'USA', 'UsA', 'United States'],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04'],
            'new_cases': [100, 150, 200, 250],
            'total_cases': [1000, 1150, 1350, 1600]
        })
        
        result = normalize_country_names(df, column='location')
        
        # All should normalize to same value regardless of case
        usa_locations = result[result['location'].str.contains('United States', case=False, na=False)]['location'].unique()
        assert len(usa_locations) == 1
        assert usa_locations[0] == 'United States'
        assert all(result['location'] == 'United States')

    def test_normalize_country_names_whitespace(self):
        """Should strip whitespace and normalize properly."""
        df = pd.DataFrame({
            'location': [' USA ', 'United States', '  UK  ', 'United Kingdom'],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04'],
            'new_cases': [100, 150, 200, 250],
            'total_cases': [1000, 1150, 1350, 1600]
        })
        
        result = normalize_country_names(df, column='location')
        
        # No leading/trailing whitespace
        for location in result['location']:
            assert location == location.strip()
        # Whitespace-padded values should normalize correctly
        assert result.iloc[0]['location'] == 'United States'
        assert result.iloc[2]['location'] == 'United Kingdom'
        # Double check no whitespace anywhere
        assert all(not loc.startswith(' ') and not loc.endswith(' ') for loc in result['location'])

    def test_normalize_country_names_common_variants(self):
        """Common variants like USA, U.S.A., US should all normalize to United States."""
        df = pd.DataFrame({
            'location': ['USA', 'United States', 'U.S.A.', 'US'],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04'],
            'new_cases': [100, 150, 200, 250],
            'total_cases': [1000, 1150, 1350, 1600]
        })
        
        result = normalize_country_names(df, column='location')
        
        # All variants should become United States
        usa_locations = result[result['location'].str.contains('United States', case=False, na=False)]['location'].unique()
        assert len(usa_locations) == 1
        assert usa_locations[0] == 'United States'
        assert all(result['location'] == 'United States')

    def test_normalize_country_names_preserves_other_columns(self):
        """Other columns shouldn't be affected by normalization."""
        df = pd.DataFrame({
            'location': ['USA', 'United States'],
            'date': ['2020-01-01', '2020-01-02'],
            'new_cases': [100, 150],
            'total_cases': [1000, 1150],
            'extra_column': ['extra1', 'extra2']
        })
        
        result = normalize_country_names(df, column='location')
        
        assert 'extra_column' in result.columns
        assert result.iloc[0]['extra_column'] == 'extra1'
        assert result.iloc[1]['extra_column'] == 'extra2'

    def test_normalize_country_names_empty_dataframe(self):
        """Empty DataFrame should stay empty after normalization."""
        df = pd.DataFrame(columns=['location', 'date', 'new_cases', 'total_cases'])
        
        result = normalize_country_names(df, column='location')
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 0
        assert 'location' in result.columns

    def test_normalize_country_names_custom_column(self):
        """Should work with different column names, not just 'location'."""
        df = pd.DataFrame({
            'country': ['USA', 'United States'],
            'date': ['2020-01-01', '2020-01-02'],
            'new_cases': [100, 150],
            'total_cases': [1000, 1150]
        })
        
        result = normalize_country_names(df, column='country')
        
        assert isinstance(result, pd.DataFrame)
        assert 'country' in result.columns
        assert all(result['country'] == 'United States')

    def test_normalize_country_names_with_nan_values(self):
        """Should handle NaN/None values without crashing."""
        df = pd.DataFrame({
            'location': ['USA', pd.NA, 'United States', None],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04'],
            'new_cases': [100, 150, 200, 250],
            'total_cases': [1000, 1150, 1350, 1600]
        })
        
        result = normalize_country_names(df, column='location')
        
        assert isinstance(result, pd.DataFrame)
        assert len(result) == 4
        # Valid names should still normalize
        assert result.iloc[0]['location'] == 'United States'
        assert result.iloc[2]['location'] == 'United States'

    def test_normalize_country_names_multiple_spaces(self):
        """Multiple spaces in names should be collapsed to single spaces."""
        df = pd.DataFrame({
            'location': ['United  States', 'United   Kingdom', '  USA  '],
            'date': ['2020-01-01', '2020-01-02', '2020-01-03'],
            'new_cases': [100, 150, 200],
            'total_cases': [1000, 1150, 1350]
        })
        
        result = normalize_country_names(df, column='location')
        
        # Should collapse multiple spaces
        assert result.iloc[0]['location'] == 'United States'
        assert result.iloc[1]['location'] == 'United Kingdom'
        assert result.iloc[2]['location'] == 'United States'

    def test_normalize_country_names_mixed_variants(self):
        """All USA variants should normalize to the same value."""
        df = pd.DataFrame({
            'location': ['usa', 'USA', 'U.S.A.', 'U.S.A', 'United States', 'United States of America'],
            'date': ['2020-01-01'] * 6,
            'new_cases': [100] * 6,
            'total_cases': [1000] * 6
        })
        
        result = normalize_country_names(df, column='location')
        
        # All should become United States
        assert all(result['location'] == 'United States')
        assert len(result['location'].unique()) == 1

    def test_normalize_country_names_invalid_column_raises_error(self):
        """Should raise error if column doesn't exist."""
        df = pd.DataFrame({
            'location': ['USA', 'United States'],
            'date': ['2020-01-01', '2020-01-02'],
            'new_cases': [100, 150],
            'total_cases': [1000, 1150]
        })
        
        with pytest.raises(ValueError, match="Column.*not found"):
            normalize_country_names(df, column='nonexistent_column')
