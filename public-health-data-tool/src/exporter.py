"""
Data export module for public health data analysis tool.

This module provides functionality to export DataFrames to CSV files.
It focuses solely on exporting and does not perform data cleaning,
filtering, or modification.
"""

import pandas as pd
from pathlib import Path


def export_dataframe_to_csv(df, output_path):
    """
    Export a pandas DataFrame to a CSV file.

    This function writes the DataFrame to a CSV file at the specified path.
    The original DataFrame is not modified. If the output directory does not
    exist, it will be created automatically.

    Args:
        df (pd.DataFrame): The DataFrame to export.
        output_path (str or Path): The file path where the CSV should be saved.

    Returns:
        None: The function writes to a file but does not return any value.

    Raises:
        PermissionError: If the file cannot be written due to permission issues.
        OSError: If the file path is invalid or cannot be created.

    Example:
        >>> df = pd.DataFrame({
        ...     'location': ['USA', 'UK'],
        ...     'new_cases': [100, 150]
        ... })
        >>> export_dataframe_to_csv(df, 'output/data.csv')
    """
    # Convert to Path object for better path handling
    output_file = Path(output_path)

    # Create parent directories if they don't exist
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Create a copy to avoid modifying the original DataFrame
    df_copy = df.copy()

    # Export to CSV using pandas
    # index=False to avoid writing row indices
    df_copy.to_csv(output_file, index=False)
