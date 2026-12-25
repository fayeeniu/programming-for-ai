"""
Test module for data_filter.py

Tests the filter_data function to ensure it correctly filters DataFrames
and handles various edge cases.
"""

import pytest
import pandas as pd
from datetime import datetime
from src.data_filter import filter_data


class TestFilterData:
    """Test cases for the filter_data function."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing."""
        return pd.DataFrame({
            'location': ['USA', 'USA', 'UK', 'UK', 'Canada', 'Canada'],
            'date': pd.to_datetime([
                '2020-01-01', '2020-01-15', '2020-01-01',
                '2020-02-01', '2020-01-01', '2020-03-01'
            ]),
            'new_cases': [100, 150, 50, 75, 200, 250],
            'total_cases': [1000, 1150, 500, 575, 2000, 2250]
        })

    def test_no_filter_conditions(self, sample_data):
        """Test that no filter conditions return the original data."""
        result = filter_data(sample_data)

        # Should return all rows unchanged
        assert len(result) == len(sample_data), "All rows should be returned"
        pd.testing.assert_frame_equal(result, sample_data), \
            "Result should be identical to input"

    def test_filter_by_location(self, sample_data):
        """Test filtering by location."""
        result = filter_data(sample_data, location='USA')

        # Should return only USA rows
        assert len(result) == 2, "Should return 2 rows for USA"
        assert all(result['location'] == 'USA'), "All rows should be USA"
        assert result.iloc[0]['location'] == 'USA'
        assert result.iloc[1]['location'] == 'USA'

    def test_filter_by_date_range(self, sample_data):
        """Test filtering by date range."""
        start_date = pd.Timestamp('2020-01-15')
        end_date = pd.Timestamp('2020-02-15')

        result = filter_data(sample_data, start_date=start_date, end_date=end_date)

        # Should return rows within date range
        assert len(result) == 2, "Should return 2 rows in date range"
        assert all(result['date'] >= start_date), "All dates should be >= start_date"
        assert all(result['date'] <= end_date), "All dates should be <= end_date"

    def test_filter_by_start_date_only(self, sample_data):
        """Test filtering by start_date only."""
        start_date = pd.Timestamp('2020-02-01')

        result = filter_data(sample_data, start_date=start_date)

        # Should return rows from start_date onwards
        assert len(result) == 2, "Should return 2 rows from start_date"
        assert all(result['date'] >= start_date), "All dates should be >= start_date"

    def test_filter_by_end_date_only(self, sample_data):
        """Test filtering by end_date only."""
        end_date = pd.Timestamp('2020-01-15')

        result = filter_data(sample_data, end_date=end_date)

        # Should return rows up to end_date (inclusive)
        # Should have 4 rows: 3 with 2020-01-01 and 1 with 2020-01-15
        assert len(result) == 4, "Should return 4 rows up to end_date"
        assert all(result['date'] <= end_date), "All dates should be <= end_date"

    def test_filter_by_location_and_date_range(self, sample_data):
        """Test filtering by both location and date range."""
        start_date = pd.Timestamp('2020-01-15')
        end_date = pd.Timestamp('2020-02-15')

        result = filter_data(
            sample_data,
            location='UK',
            start_date=start_date,
            end_date=end_date
        )

        # Should return UK rows within date range
        assert len(result) == 1, "Should return 1 UK row in date range"
        assert all(result['location'] == 'UK'), "All rows should be UK"
        assert result.iloc[0]['date'] == pd.Timestamp('2020-02-01')
        assert result.iloc[0]['date'] >= start_date
        assert result.iloc[0]['date'] <= end_date

    def test_filter_nonexistent_location(self, sample_data):
        """Test filtering with a non-existent location returns empty DataFrame."""
        result = filter_data(sample_data, location='NonExistentCountry')

        # Should return empty DataFrame, not raise error
        assert isinstance(result, pd.DataFrame), "Should return a DataFrame"
        assert len(result) == 0, "Should return empty DataFrame for non-existent location"
        assert list(result.columns) == list(sample_data.columns), \
            "Empty DataFrame should have same columns"

    def test_filter_date_range_no_matches(self, sample_data):
        """Test filtering with date range that has no matches."""
        start_date = pd.Timestamp('2021-01-01')
        end_date = pd.Timestamp('2021-12-31')

        result = filter_data(sample_data, start_date=start_date, end_date=end_date)

        # Should return empty DataFrame, not raise error
        assert isinstance(result, pd.DataFrame), "Should return a DataFrame"
        assert len(result) == 0, "Should return empty DataFrame for no matches"

    def test_filter_original_dataframe_not_modified(self, sample_data):
        """Test that the original DataFrame is not modified."""
        original_copy = sample_data.copy()

        # Apply filter
        result = filter_data(sample_data, location='USA')

        # Original should be unchanged
        pd.testing.assert_frame_equal(sample_data, original_copy), \
            "Original DataFrame should not be modified"

    def test_filter_with_string_dates(self, sample_data):
        """Test filtering with string dates (should be converted)."""
        start_date = '2020-01-15'
        end_date = '2020-02-15'

        result = filter_data(sample_data, start_date=start_date, end_date=end_date)

        # Should work with string dates
        assert len(result) == 2, "Should return 2 rows in date range"
        # Convert to Timestamp for comparison
        start_ts = pd.Timestamp(start_date)
        end_ts = pd.Timestamp(end_date)
        assert all(result['date'] >= start_ts), "All dates should be >= start_date"
        assert all(result['date'] <= end_ts), "All dates should be <= end_date"

    def test_filter_empty_dataframe(self):
        """Test filtering an empty DataFrame."""
        empty_df = pd.DataFrame(columns=['location', 'date', 'new_cases', 'total_cases'])

        result = filter_data(empty_df, location='USA')

        assert isinstance(result, pd.DataFrame), "Should return a DataFrame"
        assert len(result) == 0, "Should return empty DataFrame"

    def test_filter_preserves_all_columns(self, sample_data):
        """Test that filtering preserves all columns."""
        result = filter_data(sample_data, location='USA')

        # Should have all original columns
        assert list(result.columns) == list(sample_data.columns), \
            "All columns should be preserved"
        assert 'location' in result.columns
        assert 'date' in result.columns
        assert 'new_cases' in result.columns
        assert 'total_cases' in result.columns

    def test_filter_by_health_indicator_greater_than(self, sample_data):
        """Test filtering by health indicator with > operator."""
        result = filter_data(sample_data, health_indicator=('new_cases', '>', 100))

        # Should return rows where new_cases > 100 (150, 200, 250)
        assert len(result) == 3, "Should return 3 rows with new_cases > 100"
        assert all(result['new_cases'] > 100), "All new_cases should be > 100"

    def test_filter_by_health_indicator_less_than(self, sample_data):
        """Test filtering by health indicator with < operator."""
        result = filter_data(sample_data, health_indicator=('new_cases', '<', 100))

        # Should return rows where new_cases < 100 (50, 75)
        assert len(result) == 2, "Should return 2 rows with new_cases < 100"
        assert all(result['new_cases'] < 100), "All new_cases should be < 100"

    def test_filter_by_health_indicator_equal(self, sample_data):
        """Test filtering by health indicator with == operator."""
        result = filter_data(sample_data, health_indicator=('new_cases', '==', 100))

        # Should return rows where new_cases == 100
        assert len(result) == 1, "Should return 1 row with new_cases == 100"
        assert all(result['new_cases'] == 100), "All new_cases should be == 100"

    def test_filter_by_health_indicator_greater_equal(self, sample_data):
        """Test filtering by health indicator with >= operator."""
        result = filter_data(sample_data, health_indicator=('new_cases', '>=', 150))

        # Should return rows where new_cases >= 150 (150, 200, 250)
        assert len(result) == 3, "Should return 3 rows with new_cases >= 150"
        assert all(result['new_cases'] >= 150), "All new_cases should be >= 150"

    def test_filter_by_health_indicator_less_equal(self, sample_data):
        """Test filtering by health indicator with <= operator."""
        result = filter_data(sample_data, health_indicator=('new_cases', '<=', 75))

        # Should return rows where new_cases <= 75
        assert len(result) == 2, "Should return 2 rows with new_cases <= 75"
        assert all(result['new_cases'] <= 75), "All new_cases should be <= 75"

    def test_filter_by_health_indicator_invalid_column(self, sample_data):
        """Test filtering with invalid column name raises error."""
        with pytest.raises(ValueError, match="Column.*not found"):
            filter_data(sample_data, health_indicator=('invalid_column', '>', 100))

    def test_filter_by_health_indicator_invalid_operator(self, sample_data):
        """Test filtering with invalid operator raises error."""
        with pytest.raises(ValueError, match="Invalid operator"):
            filter_data(sample_data, health_indicator=('new_cases', 'invalid', 100))

    def test_filter_combined_criteria(self, sample_data):
        """Test filtering with combined criteria (location + health indicator)."""
        result = filter_data(
            sample_data,
            location='USA',
            health_indicator=('new_cases', '>', 100)
        )

        # Should return USA rows with new_cases > 100
        assert len(result) == 1, "Should return 1 USA row with new_cases > 100"
        assert all(result['location'] == 'USA'), "All rows should be USA"
        assert all(result['new_cases'] > 100), "All new_cases should be > 100"

    def test_filter_multiple_indicators(self, sample_data):
        """Test filtering with multiple health indicators."""
        # First filter by new_cases > 100, then by total_cases > 1000
        result1 = filter_data(sample_data, health_indicator=('new_cases', '>', 100))
        result2 = filter_data(result1, health_indicator=('total_cases', '>', 1000))

        # Should return rows matching both criteria
        assert len(result2) >= 0, "Should return valid result"
        assert all(result2['new_cases'] > 100), "All new_cases should be > 100"
        assert all(result2['total_cases'] > 1000), "All total_cases should be > 1000"
