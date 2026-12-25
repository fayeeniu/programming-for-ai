"""
Test module for data_summary.py

Tests the summarize_data function to ensure it correctly generates
summary statistics and handles various edge cases.
"""

import pytest
import pandas as pd
import numpy as np
from src.data_summary import summarize_data


class TestSummarizeData:
    """Test cases for the summarize_data function."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing."""
        return pd.DataFrame({
            'location': ['USA', 'USA', 'UK', 'UK', 'Canada', 'Canada'],
            'date': pd.to_datetime([
                '2020-01-01', '2020-01-02', '2020-01-01',
                '2020-01-02', '2020-01-01', '2020-01-02'
            ]),
            'new_cases': [100, 150, 50, 75, 200, 250],
            'total_cases': [1000, 1150, 500, 575, 2000, 2250]
        })

    def test_overall_summary_statistics(self, sample_data):
        """Test that overall summary statistics are correct."""
        result = summarize_data(sample_data)

        # Check structure
        assert isinstance(result, dict), "Result should be a dictionary"
        assert 'overall' in result, "Result should have 'overall' key"
        assert 'by_location' in result, "Result should have 'by_location' key"

        # Check overall statistics
        overall = result['overall']
        assert isinstance(overall, dict), "'overall' should be a dictionary"
        assert 'mean' in overall, "Overall should have 'mean'"
        assert 'min' in overall, "Overall should have 'min'"
        assert 'max' in overall, "Overall should have 'max'"
        assert 'count' in overall, "Overall should have 'count'"

        # Check values
        # Mean: (100 + 150 + 50 + 75 + 200 + 250) / 6 = 137.5
        assert overall['mean'] == pytest.approx(137.5), "Mean should be 137.5"
        assert overall['min'] == 50, "Min should be 50"
        assert overall['max'] == 250, "Max should be 250"
        assert overall['count'] == 6, "Count should be 6"

    def test_grouped_summary_by_location(self, sample_data):
        """Test that grouped summary by location is correct."""
        result = summarize_data(sample_data)

        # Check by_location structure
        by_location = result['by_location']
        assert isinstance(by_location, pd.DataFrame), "'by_location' should be a DataFrame"
        assert 'location' in by_location.columns, "DataFrame should have 'location' column"
        assert len(by_location) == 3, "Should have 3 locations"

        # Check statistics columns
        assert 'mean' in by_location.columns, "Should have 'mean' column"
        assert 'min' in by_location.columns, "Should have 'min' column"
        assert 'max' in by_location.columns, "Should have 'max' column"
        assert 'count' in by_location.columns, "Should have 'count' column"

        # Check USA statistics
        usa_row = by_location[by_location['location'] == 'USA'].iloc[0]
        assert usa_row['mean'] == pytest.approx(125.0), "USA mean should be 125.0"
        assert usa_row['min'] == 100, "USA min should be 100"
        assert usa_row['max'] == 150, "USA max should be 150"
        assert usa_row['count'] == 2, "USA count should be 2"

        # Check UK statistics
        uk_row = by_location[by_location['location'] == 'UK'].iloc[0]
        assert uk_row['mean'] == pytest.approx(62.5), "UK mean should be 62.5"
        assert uk_row['min'] == 50, "UK min should be 50"
        assert uk_row['max'] == 75, "UK max should be 75"
        assert uk_row['count'] == 2, "UK count should be 2"

        # Check Canada statistics
        canada_row = by_location[by_location['location'] == 'Canada'].iloc[0]
        assert canada_row['mean'] == pytest.approx(225.0), "Canada mean should be 225.0"
        assert canada_row['min'] == 200, "Canada min should be 200"
        assert canada_row['max'] == 250, "Canada max should be 250"
        assert canada_row['count'] == 2, "Canada count should be 2"

    def test_empty_dataframe(self):
        """Test handling of empty DataFrame."""
        empty_df = pd.DataFrame(columns=['location', 'date', 'new_cases', 'total_cases'])

        result = summarize_data(empty_df)

        # Should return safe empty summaries
        assert isinstance(result, dict), "Result should be a dictionary"
        assert 'overall' in result, "Result should have 'overall' key"
        assert 'by_location' in result, "Result should have 'by_location' key"

        # Check overall statistics for empty data
        overall = result['overall']
        assert overall['count'] == 0, "Count should be 0 for empty DataFrame"
        # Mean, min, max should be NaN or None for empty data
        assert pd.isna(overall['mean']) or overall['mean'] is None, \
            "Mean should be NaN or None for empty data"
        assert pd.isna(overall['min']) or overall['min'] is None, \
            "Min should be NaN or None for empty data"
        assert pd.isna(overall['max']) or overall['max'] is None, \
            "Max should be NaN or None for empty data"

        # Check by_location for empty data
        by_location = result['by_location']
        assert isinstance(by_location, pd.DataFrame), "'by_location' should be a DataFrame"
        assert len(by_location) == 0, "by_location should be empty for empty input"

    def test_original_dataframe_not_modified(self, sample_data):
        """Test that the original DataFrame is not modified."""
        original_copy = sample_data.copy()

        # Generate summary
        result = summarize_data(sample_data)

        # Original should be unchanged
        pd.testing.assert_frame_equal(sample_data, original_copy), \
            "Original DataFrame should not be modified"

    def test_single_location_summary(self):
        """Test summary with single location."""
        df = pd.DataFrame({
            'location': ['USA', 'USA', 'USA'],
            'date': pd.to_datetime(['2020-01-01', '2020-01-02', '2020-01-03']),
            'new_cases': [100, 200, 300],
            'total_cases': [1000, 1200, 1500]
        })

        result = summarize_data(df)

        # Overall statistics
        overall = result['overall']
        assert overall['mean'] == pytest.approx(200.0), "Mean should be 200.0"
        assert overall['min'] == 100, "Min should be 100"
        assert overall['max'] == 300, "Max should be 300"
        assert overall['count'] == 3, "Count should be 3"

        # By location should have one row
        by_location = result['by_location']
        assert len(by_location) == 1, "Should have 1 location"
        assert by_location.iloc[0]['location'] == 'USA', "Location should be USA"
        assert by_location.iloc[0]['mean'] == pytest.approx(200.0), "USA mean should be 200.0"

    def test_single_row_summary(self):
        """Test summary with single row."""
        df = pd.DataFrame({
            'location': ['USA'],
            'date': pd.to_datetime(['2020-01-01']),
            'new_cases': [100],
            'total_cases': [1000]
        })

        result = summarize_data(df)

        # Overall statistics
        overall = result['overall']
        assert overall['mean'] == pytest.approx(100.0), "Mean should be 100.0"
        assert overall['min'] == 100, "Min should be 100"
        assert overall['max'] == 100, "Max should be 100"
        assert overall['count'] == 1, "Count should be 1"

        # By location
        by_location = result['by_location']
        assert len(by_location) == 1, "Should have 1 location"
        assert by_location.iloc[0]['count'] == 1, "Location count should be 1"

    def test_summary_preserves_other_columns(self, sample_data):
        """Test that summary function works even with extra columns."""
        # Add extra columns
        sample_data['extra_col'] = [1, 2, 3, 4, 5, 6]
        sample_data['another_col'] = ['a', 'b', 'c', 'd', 'e', 'f']

        result = summarize_data(sample_data)

        # Should still work correctly
        assert 'overall' in result
        assert 'by_location' in result
        overall = result['overall']
        assert overall['count'] == 6, "Count should still be 6"

    def test_summary_with_identical_values(self):
        """Test summary when all new_cases values are identical."""
        df = pd.DataFrame({
            'location': ['USA', 'UK', 'Canada'],
            'date': pd.to_datetime(['2020-01-01', '2020-01-02', '2020-01-03']),
            'new_cases': [100, 100, 100],
            'total_cases': [1000, 1100, 1200]
        })

        result = summarize_data(df)

        # Overall statistics
        overall = result['overall']
        assert overall['mean'] == pytest.approx(100.0), "Mean should be 100.0"
        assert overall['min'] == 100, "Min should be 100"
        assert overall['max'] == 100, "Max should be 100"
        assert overall['count'] == 3, "Count should be 3"

        # By location - all should have same values
        by_location = result['by_location']
        assert len(by_location) == 3, "Should have 3 locations"
        for _, row in by_location.iterrows():
            assert row['mean'] == pytest.approx(100.0), "All locations should have mean 100"
            assert row['min'] == 100, "All locations should have min 100"
            assert row['max'] == 100, "All locations should have max 100"
            assert row['count'] == 1, "Each location should have count 1"

    def test_summarize_by_year(self):
        """Test summarizing data by year."""
        df = pd.DataFrame({
            'location': ['USA', 'USA', 'UK', 'UK', 'Canada', 'Canada'],
            'date': pd.to_datetime([
                '2020-01-01', '2020-06-15', '2020-03-01',
                '2021-02-01', '2020-05-01', '2021-12-31'
            ]),
            'new_cases': [100, 150, 50, 75, 200, 250],
            'total_cases': [1000, 1150, 500, 575, 2000, 2250]
        })

        from src.data_summary import summarize_by_year
        result = summarize_by_year(df)

        # Should return a DataFrame with year column
        assert isinstance(result, pd.DataFrame), "Result should be a DataFrame"
        assert 'year' in result.columns, "Should have 'year' column"
        assert len(result) == 2, "Should have 2 years (2020 and 2021)"

        # Check 2020 statistics
        year_2020 = result[result['year'] == 2020].iloc[0]
        assert year_2020['mean'] == pytest.approx(125.0), "2020 mean should be 125.0"
        assert year_2020['count'] == 4, "2020 should have 4 records"

        # Check 2021 statistics
        year_2021 = result[result['year'] == 2021].iloc[0]
        assert year_2021['mean'] == pytest.approx(162.5), "2021 mean should be 162.5"
        assert year_2021['count'] == 2, "2021 should have 2 records"

    def test_summarize_by_year_and_location(self):
        """Test summarizing data by year and location."""
        df = pd.DataFrame({
            'location': ['USA', 'USA', 'UK', 'UK', 'USA', 'UK'],
            'date': pd.to_datetime([
                '2020-01-01', '2020-06-15', '2020-03-01',
                '2021-02-01', '2021-05-01', '2021-12-31'
            ]),
            'new_cases': [100, 150, 50, 75, 200, 100],
            'total_cases': [1000, 1150, 500, 575, 2000, 675]
        })

        from src.data_summary import summarize_by_year
        result = summarize_by_year(df, group_by_location=True)

        # Should return a DataFrame with year and location columns
        assert isinstance(result, pd.DataFrame), "Result should be a DataFrame"
        assert 'year' in result.columns, "Should have 'year' column"
        assert 'location' in result.columns, "Should have 'location' column"

        # Should have multiple rows (years * locations)
        assert len(result) >= 2, "Should have multiple year-location combinations"

    def test_summarize_by_year_empty_data(self):
        """Test summarizing empty data by year."""
        empty_df = pd.DataFrame(columns=['location', 'date', 'new_cases', 'total_cases'])

        from src.data_summary import summarize_by_year
        result = summarize_by_year(empty_df)

        # Should return empty DataFrame with correct columns
        assert isinstance(result, pd.DataFrame), "Result should be a DataFrame"
        assert len(result) == 0, "Should return empty DataFrame"
        assert 'year' in result.columns, "Should have 'year' column"

    def test_summarize_by_year_invalid_date(self):
        """Test summarizing with invalid date column."""
        df = pd.DataFrame({
            'location': ['USA'],
            'date': ['invalid_date'],
            'new_cases': [100],
            'total_cases': [1000]
        })

        from src.data_summary import summarize_by_year
        # Should handle invalid dates gracefully
        # Either raise an error or return empty result
        try:
            result = summarize_by_year(df)
            # If no error, result should be empty or handle gracefully
            assert isinstance(result, pd.DataFrame), "Result should be a DataFrame"
        except (ValueError, TypeError):
            # Expected behavior for invalid dates
            pass

    def test_summarize_trends_over_time(self):
        """Test calculating trends over time."""
        df = pd.DataFrame({
            'location': ['USA', 'USA', 'USA', 'USA'],
            'date': pd.to_datetime([
                '2020-01-01', '2020-02-01', '2020-03-01', '2020-04-01'
            ]),
            'new_cases': [100, 150, 200, 250],
            'total_cases': [1000, 1150, 1350, 1600]
        })

        from src.data_summary import calculate_trends_over_time
        result = calculate_trends_over_time(df, column='new_cases')

        # Should return a dictionary with trend information
        assert isinstance(result, dict), "Result should be a dictionary"
        assert 'direction' in result, "Should have 'direction' key"
        assert 'percentage_change' in result, "Should have 'percentage_change' key"
        assert 'start_value' in result, "Should have 'start_value' key"
        assert 'end_value' in result, "Should have 'end_value' key"

        # Check trend direction (should be increasing)
        assert result['direction'] == 'increasing', "Trend should be increasing"
        assert result['start_value'] == 100, "Start value should be 100"
        assert result['end_value'] == 250, "End value should be 250"

    def test_calculate_trend_direction(self):
        """Test calculating trend direction."""
        from src.data_summary import get_trend_direction

        # Test increasing trend
        increasing_values = [100, 150, 200, 250]
        direction = get_trend_direction(increasing_values)
        assert direction == 'increasing', "Should detect increasing trend"

        # Test decreasing trend
        decreasing_values = [250, 200, 150, 100]
        direction = get_trend_direction(decreasing_values)
        assert direction == 'decreasing', "Should detect decreasing trend"

        # Test stable trend
        stable_values = [100, 100, 100, 100]
        direction = get_trend_direction(stable_values)
        assert direction == 'stable', "Should detect stable trend"

    def test_calculate_trend_percentage(self):
        """Test calculating trend percentage change."""
        from src.data_summary import calculate_trends_over_time

        # Test increasing trend
        df_increasing = pd.DataFrame({
            'location': ['USA', 'USA'],
            'date': pd.to_datetime(['2020-01-01', '2020-02-01']),
            'new_cases': [100, 150],
            'total_cases': [1000, 1150]
        })
        result = calculate_trends_over_time(df_increasing, column='new_cases')
        assert result['percentage_change'] == pytest.approx(50.0), "Should calculate 50% increase"

        # Test decreasing trend
        df_decreasing = pd.DataFrame({
            'location': ['USA', 'USA'],
            'date': pd.to_datetime(['2020-01-01', '2020-02-01']),
            'new_cases': [200, 100],
            'total_cases': [2000, 2100]
        })
        result = calculate_trends_over_time(df_decreasing, column='new_cases')
        assert result['percentage_change'] == pytest.approx(-50.0), "Should calculate 50% decrease"
