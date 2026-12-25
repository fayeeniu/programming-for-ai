"""
Data loading module for public health data analysis tool.

This module provides functionality to load CSV files into pandas DataFrames.
It focuses solely on data loading and does not perform any data cleaning,
filtering, or modification.
"""

import pandas as pd
from pathlib import Path


def load_csv(filepath):
    """
    Load a CSV file and return it as a pandas DataFrame.

    This function only loads the CSV file without any data cleaning,
    filtering, or modification. The data is returned exactly as it appears
    in the CSV file.

    Args:
        filepath (str or Path): Path to the CSV file to load.

    Returns:
        pd.DataFrame: A pandas DataFrame containing the data from the CSV file.
            Returns an empty DataFrame if the CSV file is empty.

    Raises:
        FileNotFoundError: If the specified file path does not exist.

    Example:
        >>> df = load_csv("data/raw/health_data.csv")
        >>> print(df.head())
    """
    # Convert to Path object for better path handling
    file_path = Path(filepath)

    # Check if file exists (pandas will raise FileNotFoundError, but we can be explicit)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {filepath}")

    # Load CSV file using pandas
    # No additional parameters to keep it simple and return raw data
    try:
        df = pd.read_csv(file_path)
    except pd.errors.EmptyDataError:
        # Return an empty DataFrame if the file is empty
        return pd.DataFrame()

    return df
