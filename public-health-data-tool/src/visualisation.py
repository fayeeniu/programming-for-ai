"""
Visualization functions for public health data.
Assumes data is already cleaned before passing it here.
"""

import matplotlib
matplotlib.use('Agg')  # non-interactive backend for server environments
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path


def plot_cases_over_time(df, location):
    """Plot new cases over time for a given location. Needs 'date' and 'new_cases' columns."""
    if df.empty or len(df) == 0:
        print(f"No data available to plot for location: {location}")
        return

    plt.figure(figsize=(10, 6))
    plt.plot(df['date'], df['new_cases'], marker='o', linestyle='-', linewidth=2)
    plt.title(f'New Cases Over Time - {location}', fontsize=14, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('New Cases', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    # save to file
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "cases_over_time.png"
    plt.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Chart saved to {output_file}")
    plt.close()


def plot_bar_chart(df, x_column, y_column, title, output_file=None):
    """Create a bar chart. Returns None if empty, raises KeyError if columns missing."""
    if df.empty or len(df) == 0:
        return None

    if x_column not in df.columns:
        raise KeyError(f"Column '{x_column}' not found in DataFrame")
    if y_column not in df.columns:
        raise KeyError(f"Column '{y_column}' not found in DataFrame")

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(df[x_column], df[y_column], color='steelblue', alpha=0.7)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xlabel(x_column.replace('_', ' ').title(), fontsize=12)
    ax.set_ylabel(y_column.replace('_', ' ').title(), fontsize=12)
    plt.xticks(rotation=45, ha='right')
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()

    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Chart saved to {output_path}")

    return fig


def plot_cases_by_location(df):
    """Bar chart of cases by location. Needs 'location' and 'new_cases' columns."""
    if df.empty or len(df) == 0:
        return None

    required_columns = ['location', 'new_cases']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise KeyError(f"Missing required columns: {missing_columns}")

    return plot_bar_chart(
        df,
        x_column='location',
        y_column='new_cases',
        title='New Cases by Location'
    )


def plot_summary_by_year(df, group_by_location=False):
    """Aggregate by year and plot. Can group by location too if needed."""
    if df.empty or len(df) == 0:
        return None

    if 'date' not in df.columns:
        raise KeyError("Column 'date' not found in DataFrame")
    if 'new_cases' not in df.columns:
        raise KeyError("Column 'new_cases' not found in DataFrame")

    df_copy = df.copy()
    df_copy['year'] = pd.to_datetime(df_copy['date']).dt.year

    if group_by_location and 'location' in df_copy.columns:
        summary = df_copy.groupby(['year', 'location'])['new_cases'].sum().reset_index()
        
        fig, ax = plt.subplots(figsize=(12, 6))
        years = sorted(summary['year'].unique())
        locations = sorted(summary['location'].unique())
        x = range(len(years))
        width = 0.8 / len(locations)
        
        for i, location in enumerate(locations):
            location_data = summary[summary['location'] == location]
            values = [location_data[location_data['year'] == year]['new_cases'].sum() 
                     if len(location_data[location_data['year'] == year]) > 0 else 0 
                     for year in years]
            offset = (i - len(locations) / 2 + 0.5) * width
            ax.bar([xi + offset for xi in x], values, width, label=location, alpha=0.7)
        
        ax.set_xlabel('Year', fontsize=12)
        ax.set_ylabel('Total New Cases', fontsize=12)
        ax.set_title('New Cases by Year and Location', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(years)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        return fig
    else:
        summary = df_copy.groupby('year')['new_cases'].sum().reset_index()
        summary.columns = ['year', 'total_cases']
        return plot_bar_chart(
            summary,
            x_column='year',
            y_column='total_cases',
            title='New Cases by Year'
        )


def plot_trends_over_time(df, column='new_cases'):
    """Line chart showing trends over time. Needs 'date' column and the column to plot."""
    if df.empty or len(df) == 0:
        return None

    if 'date' not in df.columns or column not in df.columns:
        return None

    fig, ax = plt.subplots(figsize=(10, 6))
    df_sorted = df.sort_values('date').copy()
    ax.plot(df_sorted['date'], df_sorted[column], 
            marker='o', linestyle='-', linewidth=2, markersize=4)

    column_title = column.replace('_', ' ').title()
    ax.set_title(f'{column_title} Trends Over Time', fontsize=14, fontweight='bold')
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel(column_title, fontsize=12)
    plt.xticks(rotation=45, ha='right')
    ax.grid(True, alpha=0.3)
    plt.tight_layout()

    return fig


def plot_comparison_chart(df, x_column, y_columns, title):
    """Grouped bar chart comparing multiple metrics. y_columns is a list of column names."""
    if df.empty or len(df) == 0:
        return None

    if x_column not in df.columns:
        raise KeyError(f"Column '{x_column}' not found in DataFrame")
    
    missing_columns = [col for col in y_columns if col not in df.columns]
    if missing_columns:
        raise KeyError(f"Columns not found in DataFrame: {missing_columns}")

    fig, ax = plt.subplots(figsize=(12, 6))
    x = range(len(df))
    width = 0.8 / len(y_columns)
    
    for i, y_col in enumerate(y_columns):
        offset = (i - len(y_columns) / 2 + 0.5) * width
        ax.bar([xi + offset for xi in x], df[y_col], width, 
               label=y_col.replace('_', ' ').title(), alpha=0.7)

    ax.set_xlabel(x_column.replace('_', ' ').title(), fontsize=12)
    ax.set_ylabel('Value', fontsize=12)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(df[x_column], rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()

    return fig
