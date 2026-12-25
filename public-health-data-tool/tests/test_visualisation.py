"""
Test module for visualisation.py

Tests the visualization functions to ensure they correctly create charts
and handle various edge cases.
"""

import pytest
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import tempfile
import os
from src.visualisation import (
    plot_bar_chart,
    plot_cases_by_location,
    plot_summary_by_year,
    plot_trends_over_time,
    plot_comparison_chart
)


class TestPlotBarChart:
    """Test cases for the plot_bar_chart function."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing."""
        return pd.DataFrame({
            'category': ['A', 'B', 'C'],
            'value': [100, 200, 150]
        })

    def test_plot_bar_chart(self, sample_data):
        """Test that plot_bar_chart creates a bar chart."""
        # This should create a bar chart without errors
        result = plot_bar_chart(
            sample_data,
            x_column='category',
            y_column='value',
            title='Test Bar Chart'
        )
        
        # Function should complete without raising exceptions
        assert result is None or isinstance(result, plt.Figure)
        plt.close('all')  # Clean up

    def test_plot_bar_chart_empty_data(self):
        """Test plot_bar_chart handles empty DataFrame."""
        empty_df = pd.DataFrame(columns=['category', 'value'])
        
        # Should handle empty data gracefully
        result = plot_bar_chart(
            empty_df,
            x_column='category',
            y_column='value',
            title='Empty Chart'
        )
        
        assert result is None
        plt.close('all')

    def test_plot_bar_chart_invalid_columns(self, sample_data):
        """Test plot_bar_chart handles invalid column names."""
        # Should raise appropriate error for invalid columns
        with pytest.raises((KeyError, ValueError)):
            plot_bar_chart(
                sample_data,
                x_column='nonexistent',
                y_column='value',
                title='Invalid Chart'
            )
        
        with pytest.raises((KeyError, ValueError)):
            plot_bar_chart(
                sample_data,
                x_column='category',
                y_column='nonexistent',
                title='Invalid Chart'
            )
        
        plt.close('all')

    def test_plot_bar_chart_saves_to_file(self, sample_data):
        """Test that plot_bar_chart can save to a file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "test_bar_chart.png"
            
            plot_bar_chart(
                sample_data,
                x_column='category',
                y_column='value',
                title='Test Chart',
                output_file=str(output_file)
            )
            
            # Check if file was created
            assert output_file.exists(), "Chart file should be created"
            plt.close('all')


class TestPlotCasesByLocation:
    """Test cases for the plot_cases_by_location function."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data with location and cases."""
        return pd.DataFrame({
            'location': ['USA', 'UK', 'Canada'],
            'new_cases': [1000, 500, 750],
            'total_cases': [10000, 5000, 7500]
        })

    def test_plot_cases_by_location(self, sample_data):
        """Test that plot_cases_by_location creates a bar chart."""
        result = plot_cases_by_location(sample_data)
        
        # Function should complete without raising exceptions
        assert result is None or isinstance(result, plt.Figure)
        plt.close('all')

    def test_plot_cases_by_location_empty_data(self):
        """Test plot_cases_by_location handles empty DataFrame."""
        empty_df = pd.DataFrame(columns=['location', 'new_cases'])
        
        result = plot_cases_by_location(empty_df)
        
        assert result is None
        plt.close('all')

    def test_plot_cases_by_location_missing_columns(self):
        """Test plot_cases_by_location handles missing required columns."""
        df = pd.DataFrame({
            'location': ['USA', 'UK'],
            'other_column': [100, 200]
        })
        
        with pytest.raises((KeyError, ValueError)):
            plot_cases_by_location(df)
        
        plt.close('all')


class TestPlotSummaryByYear:
    """Test cases for the plot_summary_by_year function."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data with date and cases."""
        return pd.DataFrame({
            'date': pd.to_datetime([
                '2020-01-01', '2020-06-01', '2021-01-01', '2021-06-01'
            ]),
            'new_cases': [100, 150, 200, 250],
            'location': ['USA', 'USA', 'UK', 'UK']
        })

    def test_plot_summary_by_year(self, sample_data):
        """Test that plot_summary_by_year creates a bar chart."""
        result = plot_summary_by_year(sample_data)
        
        # Function should complete without raising exceptions
        assert result is None or isinstance(result, plt.Figure)
        plt.close('all')

    def test_plot_summary_by_year_empty_data(self):
        """Test plot_summary_by_year handles empty DataFrame."""
        empty_df = pd.DataFrame(columns=['date', 'new_cases'])
        
        result = plot_summary_by_year(empty_df)
        
        assert result is None
        plt.close('all')

    def test_plot_summary_by_year_group_by_location(self, sample_data):
        """Test plot_summary_by_year with group_by_location parameter."""
        result = plot_summary_by_year(sample_data, group_by_location=True)
        
        assert result is None or isinstance(result, plt.Figure)
        plt.close('all')


class TestPlotTrendsOverTime:
    """Test cases for the plot_trends_over_time function."""

    @pytest.fixture
    def sample_data(self):
        """Create sample time series data."""
        return pd.DataFrame({
            'date': pd.to_datetime([
                '2020-01-01', '2020-02-01', '2020-03-01',
                '2020-04-01', '2020-05-01'
            ]),
            'new_cases': [100, 150, 200, 180, 220]
        })

    def test_plot_trends_over_time(self, sample_data):
        """Test that plot_trends_over_time creates a trend chart."""
        result = plot_trends_over_time(sample_data, column='new_cases')
        
        # Function should complete without raising exceptions
        assert result is None or isinstance(result, plt.Figure)
        plt.close('all')

    def test_plot_trends_over_time_empty_data(self):
        """Test plot_trends_over_time handles empty DataFrame."""
        empty_df = pd.DataFrame(columns=['date', 'new_cases'])
        
        result = plot_trends_over_time(empty_df, column='new_cases')
        
        assert result is None
        plt.close('all')

    def test_plot_trends_over_time_invalid_column(self, sample_data):
        """Test plot_trends_over_time handles invalid column name."""
        result = plot_trends_over_time(sample_data, column='nonexistent')
        
        # Should handle gracefully (return None or raise appropriate error)
        assert result is None
        plt.close('all')

    def test_plot_trends_over_time_different_column(self, sample_data):
        """Test plot_trends_over_time with different column."""
        sample_data['total_deaths'] = [10, 15, 20, 18, 22]
        result = plot_trends_over_time(sample_data, column='total_deaths')
        
        assert result is None or isinstance(result, plt.Figure)
        plt.close('all')


class TestPlotComparisonChart:
    """Test cases for the plot_comparison_chart function."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data for comparison."""
        return pd.DataFrame({
            'location': ['USA', 'UK', 'Canada'],
            'new_cases': [1000, 500, 750],
            'total_cases': [10000, 5000, 7500],
            'new_deaths': [50, 25, 40]
        })

    def test_plot_comparison_chart(self, sample_data):
        """Test that plot_comparison_chart creates a comparison chart."""
        result = plot_comparison_chart(
            sample_data,
            x_column='location',
            y_columns=['new_cases', 'total_cases'],
            title='Comparison Chart'
        )
        
        # Function should complete without raising exceptions
        assert result is None or isinstance(result, plt.Figure)
        plt.close('all')

    def test_plot_comparison_chart_empty_data(self):
        """Test plot_comparison_chart handles empty DataFrame."""
        empty_df = pd.DataFrame(columns=['location', 'new_cases', 'total_cases'])
        
        result = plot_comparison_chart(
            empty_df,
            x_column='location',
            y_columns=['new_cases', 'total_cases'],
            title='Empty Comparison'
        )
        
        assert result is None
        plt.close('all')

    def test_plot_comparison_chart_invalid_columns(self, sample_data):
        """Test plot_comparison_chart handles invalid column names."""
        with pytest.raises((KeyError, ValueError)):
            plot_comparison_chart(
                sample_data,
                x_column='nonexistent',
                y_columns=['new_cases'],
                title='Invalid Chart'
            )
        
        with pytest.raises((KeyError, ValueError)):
            plot_comparison_chart(
                sample_data,
                x_column='location',
                y_columns=['nonexistent'],
                title='Invalid Chart'
            )
        
        plt.close('all')


class TestSaveChartToFile:
    """Test cases for saving charts to files."""

    @pytest.fixture
    def sample_data(self):
        """Create sample data for testing."""
        return pd.DataFrame({
            'category': ['A', 'B', 'C'],
            'value': [100, 200, 150]
        })

    def test_save_chart_to_file(self, sample_data):
        """Test that charts can be saved to a file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "test_chart.png"
            
            # Test with plot_bar_chart
            plot_bar_chart(
                sample_data,
                x_column='category',
                y_column='value',
                title='Test Chart',
                output_file=str(output_file)
            )
            
            assert output_file.exists(), "Chart file should be created"
            assert output_file.stat().st_size > 0, "Chart file should not be empty"
            plt.close('all')

    def test_save_chart_with_custom_filename(self, sample_data):
        """Test saving chart with custom filename."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "custom_name.jpg"
            
            plot_bar_chart(
                sample_data,
                x_column='category',
                y_column='value',
                title='Test Chart',
                output_file=str(output_file)
            )
            
            assert output_file.exists(), "Chart file should be created"
            plt.close('all')

