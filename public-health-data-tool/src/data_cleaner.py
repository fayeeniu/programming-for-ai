"""
Data cleaning utilities for public health data.

Just handles cleaning and validation - no filtering or visualization here.
"""

import pandas as pd


def clean_data(df):
    """
    Clean public health data DataFrame.
    
    Checks required columns, converts dates, and drops rows with missing new_cases.
    Needs: location, date, new_cases, total_cases
    """
    required_columns = ['location', 'date', 'new_cases', 'total_cases']

    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(
            f"Required column(s) missing: {', '.join(missing_columns)}. "
            f"Required columns are: {', '.join(required_columns)}"
        )

    # Don't modify original
    cleaned_df = df.copy()

    cleaned_df['date'] = pd.to_datetime(cleaned_df['date'])
    cleaned_df = cleaned_df.dropna(subset=['new_cases'])

    return cleaned_df


def normalize_country_names(df, column='location'):
    """
    Normalize country names - handles variants like USA/US, UK/GB, etc.
    
    Strips whitespace and standardizes common country name variations.
    """
    normalized_df = df.copy()
    
    if column not in normalized_df.columns:
        raise ValueError(f"Column '{column}' not found in DataFrame")
    
    # Strip whitespace first
    normalized_df[column] = normalized_df[column].astype(str).str.strip()
    
    # Map common variants to standard names
    country_mappings = {
        'usa': 'United States',
        'u.s.a.': 'United States',
        'u.s.a': 'United States',
        'us': 'United States',
        'united states of america': 'United States',
        'uk': 'United Kingdom',
        'u.k.': 'United Kingdom',
        'u.k': 'United Kingdom',
        'great britain': 'United Kingdom',
        'gb': 'United Kingdom',
    }
    
    # Lowercase for comparison, then apply mappings
    normalized_df[column] = normalized_df[column].str.lower()
    for variant, standard in country_mappings.items():
        normalized_df.loc[normalized_df[column] == variant, column] = standard
    
    # Title case for final format
    normalized_df[column] = normalized_df[column].str.title()
    
    # Fix special cases that got messed up by title()
    special_cases = {
        'United States': 'United States',
        'United Kingdom': 'United Kingdom',
    }
    for variant, standard in special_cases.items():
        normalized_df.loc[normalized_df[column].str.lower() == variant.lower(), column] = standard
    
    return normalized_df
