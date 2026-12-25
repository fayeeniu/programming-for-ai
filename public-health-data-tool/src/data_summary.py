"""
Data summary module for public health data analysis tool.

This module provides functionality to generate summary statistics from DataFrames.
It focuses solely on summarization and does not perform cleaning or filtering.
Data passed to this module is expected to be already cleaned and filtered.
"""

import pandas as pd
import numpy as np


def summarize_data(df):
    """
    Generate summary statistics for the new_cases column.

    This function calculates overall statistics and grouped statistics by location.
    The summary focuses on the new_cases column and provides mean, min, max,
    and count statistics.

    Args:
        df (pd.DataFrame): The DataFrame to summarize. Should be already
            cleaned and filtered. Must contain 'location' and 'new_cases' columns.

    Returns:
        dict: A dictionary containing:
            - "overall": A dictionary with keys 'mean', 'min', 'max', 'count'
              representing overall statistics for new_cases
            - "by_location": A pandas DataFrame with columns 'location', 'mean',
              'min', 'max', 'count' representing statistics grouped by location

        For empty DataFrames, returns safe empty summaries:
            - overall: count=0, mean/min/max are NaN
            - by_location: empty DataFrame with appropriate columns

    Example:
        >>> df = pd.DataFrame({
        ...     'location': ['USA', 'UK'],
        ...     'new_cases': [100, 150]
        ... })
        >>> summary = summarize_data(df)
        >>> print(summary['overall']['mean'])
        >>> print(summary['by_location'])
    """
    # Create a copy to avoid modifying the original DataFrame
    df_copy = df.copy()

    # Initialize result structure
    result = {
        'overall': {},
        'by_location': pd.DataFrame()
    }

    # Handle empty DataFrame
    if len(df_copy) == 0:
        result['overall'] = {
            'mean': np.nan,
            'min': np.nan,
            'max': np.nan,
            'count': 0
        }
        result['by_location'] = pd.DataFrame(columns=['location', 'mean', 'min', 'max', 'count'])
        return result

    # Calculate overall statistics for new_cases
    result['overall'] = {
        'mean': float(df_copy['new_cases'].mean()),
        'min': float(df_copy['new_cases'].min()),
        'max': float(df_copy['new_cases'].max()),
        'count': int(df_copy['new_cases'].count())
    }

    # Calculate grouped statistics by location
    grouped = df_copy.groupby('location')['new_cases'].agg(['mean', 'min', 'max', 'count'])
    grouped = grouped.reset_index()
    grouped.columns = ['location', 'mean', 'min', 'max', 'count']

    # Convert numeric columns to appropriate types
    grouped['mean'] = grouped['mean'].astype(float)
    grouped['min'] = grouped['min'].astype(float)
    grouped['max'] = grouped['max'].astype(float)
    grouped['count'] = grouped['count'].astype(int)

    result['by_location'] = grouped

    return result


def summarize_by_year(df, group_by_location=False):
    """
    Generate summary statistics grouped by year.

    This function extracts the year from the date column and groups data by year,
    calculating mean, min, max, and count statistics for the new_cases column.

    Args:
        df (pd.DataFrame): The DataFrame to summarize. Should be already
            cleaned and filtered. Must contain 'date' and 'new_cases' columns.
        group_by_location (bool, optional): If True, also group by location.
            Defaults to False.

    Returns:
        pd.DataFrame: A DataFrame with columns 'year', 'mean', 'min', 'max', 'count'.
            If group_by_location is True, also includes 'location' column.
            Returns empty DataFrame with correct columns if input is empty.

    Example:
        >>> df = pd.DataFrame({
        ...     'date': pd.to_datetime(['2020-01-01', '2021-02-01']),
        ...     'new_cases': [100, 150]
        ... })
        >>> summary = summarize_by_year(df)
        >>> print(summary)
    """
    # Create a copy to avoid modifying the original DataFrame
    df_copy = df.copy()

    # Handle empty DataFrame
    if len(df_copy) == 0:
        columns = ['year', 'mean', 'min', 'max', 'count']
        if group_by_location:
            columns.insert(1, 'location')
        return pd.DataFrame(columns=columns)

    # Ensure date column is datetime
    if not pd.api.types.is_datetime64_any_dtype(df_copy['date']):
        df_copy['date'] = pd.to_datetime(df_copy['date'], errors='coerce')

    # Extract year from date
    df_copy['year'] = df_copy['date'].dt.year

    # Drop rows with invalid dates
    df_copy = df_copy.dropna(subset=['year', 'new_cases'])

    # Group by year (and optionally location)
    if group_by_location:
        if 'location' not in df_copy.columns:
            raise ValueError("DataFrame must contain 'location' column when group_by_location=True")
        grouped = df_copy.groupby(['year', 'location'])['new_cases'].agg(['mean', 'min', 'max', 'count'])
        grouped = grouped.reset_index()
    else:
        grouped = df_copy.groupby('year')['new_cases'].agg(['mean', 'min', 'max', 'count'])
        grouped = grouped.reset_index()

    # Convert numeric columns to appropriate types
    grouped['mean'] = grouped['mean'].astype(float)
    grouped['min'] = grouped['min'].astype(float)
    grouped['max'] = grouped['max'].astype(float)
    grouped['count'] = grouped['count'].astype(int)
    grouped['year'] = grouped['year'].astype(int)

    return grouped


def calculate_trends_over_time(df, column='new_cases'):
    """
    Calculate trends over time for a specified column.

    This function analyzes the trend direction and percentage change from the
    first to the last value in the time series.

    Args:
        df (pd.DataFrame): The DataFrame to analyze. Should be already
            cleaned and filtered. Must contain 'date' and the specified column.
        column (str, optional): Column name to analyze. Defaults to 'new_cases'.

    Returns:
        dict: A dictionary containing:
            - 'direction': 'increasing', 'decreasing', or 'stable'
            - 'percentage_change': Percentage change from first to last value
            - 'start_value': First value in the series
            - 'end_value': Last value in the series

    Example:
        >>> df = pd.DataFrame({
        ...     'date': pd.to_datetime(['2020-01-01', '2020-02-01']),
        ...     'new_cases': [100, 150]
        ... })
        >>> trends = calculate_trends_over_time(df, column='new_cases')
        >>> print(trends['direction'])
    """
    # Create a copy to avoid modifying the original DataFrame
    df_copy = df.copy()

    # Handle empty DataFrame
    if len(df_copy) == 0 or column not in df_copy.columns:
        return {
            'direction': 'stable',
            'percentage_change': 0.0,
            'start_value': None,
            'end_value': None
        }

    # Ensure date column is datetime and sort by date
    if not pd.api.types.is_datetime64_any_dtype(df_copy['date']):
        df_copy['date'] = pd.to_datetime(df_copy['date'], errors='coerce')

    df_copy = df_copy.sort_values('date')
    df_copy = df_copy.dropna(subset=[column, 'date'])

    if len(df_copy) == 0:
        return {
            'direction': 'stable',
            'percentage_change': 0.0,
            'start_value': None,
            'end_value': None
        }

    # Get values
    values = df_copy[column].tolist()
    start_value = float(values[0])
    end_value = float(values[-1])

    # Calculate percentage change
    if start_value == 0:
        percentage_change = 0.0 if end_value == 0 else float('inf')
    else:
        percentage_change = ((end_value - start_value) / start_value) * 100

    # Determine direction
    direction = get_trend_direction(values)

    return {
        'direction': direction,
        'percentage_change': float(percentage_change),
        'start_value': start_value,
        'end_value': end_value
    }


def get_trend_direction(values):
    """
    Determine the trend direction from a list of values.

    Args:
        values (list): List of numeric values to analyze.

    Returns:
        str: 'increasing' if values generally increase, 'decreasing' if they
            generally decrease, or 'stable' if they remain constant.

    Example:
        >>> get_trend_direction([100, 150, 200])
        'increasing'
        >>> get_trend_direction([200, 150, 100])
        'decreasing'
        >>> get_trend_direction([100, 100, 100])
        'stable'
    """
    if not values or len(values) < 2:
        return 'stable'

    # Convert to float and filter out NaN
    numeric_values = [float(v) for v in values if pd.notna(v)]
    if len(numeric_values) < 2:
        return 'stable'

    start_value = numeric_values[0]
    end_value = numeric_values[-1]

    # Calculate threshold for "stable" (1% change)
    threshold = abs(start_value * 0.01) if start_value != 0 else 0.01

    if abs(end_value - start_value) <= threshold:
        return 'stable'
    elif end_value > start_value:
        return 'increasing'
    else:
        return 'decreasing'
