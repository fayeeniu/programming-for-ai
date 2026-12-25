"""
CSV Data Loader and Processor
Functions for loading CSV files, grouping transactions, and building graphs

Main functions:
- load_transactions_from_csv: Load CSV file and return data as list of dictionaries
- group_by_transaction: Group CSV rows by (Member_number, Date) into transactions
- build_graph_from_transactions: Build ItemGraph from grouped transactions
"""
import csv
from collections import defaultdict
from typing import List, Dict, Tuple

from graph import ItemGraph


def load_transactions_from_csv(csv_path: str) -> List[Dict[str, str]]:
    """
    Load CSV file and return data as a list of dictionaries
    
    Expected CSV format:
    - Header: Member_number, Date, itemDescription
    - Each row represents one item purchased by a member on a specific date
    
    Args:
        csv_path: Path to the CSV file
        
    Returns:
        List of dictionaries, each containing 'Member_number', 'Date', and 'itemDescription'
        
    Raises:
        FileNotFoundError: If the CSV file does not exist
        ValueError: If the CSV file is missing required columns
    """
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            # Verify required columns exist
            if not reader.fieldnames:
                return []
            
            required_columns = {'Member_number', 'Date', 'itemDescription'}
            if not required_columns.issubset(set(reader.fieldnames)):
                missing = required_columns - set(reader.fieldnames)
                raise ValueError(f"CSV file is missing required columns: {missing}")
            
            # Read all rows into a list
            data = list(reader)
            return data
            
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {csv_path}")


def group_by_transaction(data: List[Dict[str, str]]) -> Dict[Tuple[str, str], List[str]]:
    """
    Group CSV data rows into transactions based on (Member_number, Date) pairs
    
    A transaction is identified by a unique combination of Member_number and Date.
    All items purchased by the same member on the same date belong to the same transaction.
    
    Args:
        data: List of dictionaries from CSV, each with 'Member_number', 'Date', 'itemDescription'
        
    Returns:
        Dictionary mapping (Member_number, Date) tuples to lists of item descriptions
        Example: {('1808', '21-07-2015'): ['tropical fruit', 'whole milk', 'bread'], ...}
    """
    transactions = defaultdict(list)
    
    for row in data:
        member_number = row['Member_number']
        date = row['Date']
        item_description = row['itemDescription']
        
        # Use (Member_number, Date) as the transaction key
        transaction_key = (member_number, date)
        transactions[transaction_key].append(item_description)
    
    return dict(transactions)


def build_graph_from_transactions(transactions: Dict[Tuple[str, str], List[str]], 
                                   graph: ItemGraph) -> ItemGraph:
    """
    Build an ItemGraph from grouped transactions
    
    For each transaction, all items are paired together to form edges in the graph.
    Edge weights represent the co-occurrence frequency (how many times two items
    were purchased together in the same transaction).
    
    Args:
        transactions: Dictionary mapping (Member_number, Date) to list of items
        graph: ItemGraph instance to build (will be modified in place)
        
    Returns:
        The same graph instance (for convenience)
    """
    for transaction_items in transactions.values():
        # Add transaction to graph (graph.add_transaction handles pairing items)
        graph.add_transaction(transaction_items)
    
    return graph


def load_and_build_graph(csv_path: str, graph: ItemGraph = None) -> ItemGraph:
    """
    Convenience function: Load CSV, group transactions, and build graph in one step
    
    This is a high-level function that combines all three steps:
    1. Load CSV file
    2. Group rows into transactions
    3. Build graph from transactions
    
    Args:
        csv_path: Path to the CSV file
        graph: Optional ItemGraph instance. If None, creates a new graph.
        
    Returns:
        ItemGraph instance containing all co-occurrence relationships
    """
    if graph is None:
        graph = ItemGraph()
    
    # Step 1: Load CSV data
    data = load_transactions_from_csv(csv_path)
    
    # Step 2: Group into transactions
    transactions = group_by_transaction(data)
    
    # Step 3: Build graph
    build_graph_from_transactions(transactions, graph)
    
    return graph

