"""
Data filtering module for public health data analysis tool.

This module provides functionality to filter DataFrames based on various criteria.
It focuses solely on filtering and does not perform cleaning or summarization.
Data passed to this module is expected to be already cleaned and validated.
"""

import pandas as pd


def filter_data(df, location=None, start_date=None, end_date=None, health_indicator=None):
    """
    Filter a pandas DataFrame based on location, date range, and/or health indicators.

    This function applies optional filters to the DataFrame:
    - Filter by location (exact match)
    - Filter by date range (inclusive of start_date and end_date)
    - Filter by health indicator (column, operator, value)
    - Filters can be combined

    Args:
        df (pd.DataFrame): The DataFrame to filter. Should be already cleaned.
        location (str, optional): Location name to filter by. Defaults to None.
        start_date (str or pd.Timestamp, optional): Start date for date range
            (inclusive). Defaults to None.
        end_date (str or pd.Timestamp, optional): End date for date range
            (inclusive). Defaults to None.
        health_indicator (tuple, optional): Health indicator filter as a tuple
            (column, operator, value). Supported operators: '>', '<', '==', '>=', '<='.
            Defaults to None.

    Returns:
        pd.DataFrame: A filtered DataFrame containing only rows that match
            the filter criteria. Returns an empty DataFrame if no rows match.
            Returns the original data if no filters are provided.

    Raises:
        ValueError: If health_indicator column is not found in DataFrame or
            if operator is invalid.

    Example:
        >>> df = pd.DataFrame({
        ...     'location': ['USA', 'UK'],
        ...     'date': pd.to_datetime(['2020-01-01', '2020-02-01']),
        ...     'new_cases': [100, 150]
        ... })
        >>> # Filter by location
        >>> filtered = filter_data(df, location='USA')
        >>> # Filter by date range
        >>> filtered = filter_data(df, start_date='2020-01-01', end_date='2020-01-31')
        >>> # Filter by health indicator
        >>> filtered = filter_data(df, health_indicator=('new_cases', '>', 100))
        >>> # Combine filters
        >>> filtered = filter_data(df, location='USA', health_indicator=('new_cases', '>', 100))
    """
    # Create a copy to avoid modifying the original DataFrame
    filtered_df = df.copy()

    # Apply location filter if provided
    if location is not None:
        filtered_df = filtered_df[filtered_df['location'] == location]

    # Apply date range filters if provided
    if start_date is not None:
        # Convert to Timestamp if string is provided
        start_ts = pd.Timestamp(start_date) if isinstance(start_date, str) else start_date
        filtered_df = filtered_df[filtered_df['date'] >= start_ts]

    if end_date is not None:
        # Convert to Timestamp if string is provided
        end_ts = pd.Timestamp(end_date) if isinstance(end_date, str) else end_date
        filtered_df = filtered_df[filtered_df['date'] <= end_ts]

    # Apply health indicator filter if provided
    if health_indicator is not None:
        if not isinstance(health_indicator, tuple) or len(health_indicator) != 3:
            raise ValueError("health_indicator must be a tuple of (column, operator, value)")

        column, operator, value = health_indicator

        # Validate column exists
        if column not in filtered_df.columns:
            raise ValueError(f"Column '{column}' not found in DataFrame")

        # Validate operator
        valid_operators = ['>', '<', '==', '>=', '<=']
        if operator not in valid_operators:
            raise ValueError(f"Invalid operator '{operator}'. Supported operators: {valid_operators}")

        # Apply filter based on operator
        if operator == '>':
            filtered_df = filtered_df[filtered_df[column] > value]
        elif operator == '<':
            filtered_df = filtered_df[filtered_df[column] < value]
        elif operator == '==':
            filtered_df = filtered_df[filtered_df[column] == value]
        elif operator == '>=':
            filtered_df = filtered_df[filtered_df[column] >= value]
        elif operator == '<=':
            filtered_df = filtered_df[filtered_df[column] <= value]

    return filtered_df
