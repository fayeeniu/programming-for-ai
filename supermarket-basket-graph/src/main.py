"""
Main entry point - loads data, builds graph, and starts the query interface
"""
import os
import sys
from pathlib import Path

from graph import ItemGraph
from loader import load_and_build_graph, group_by_transaction, load_transactions_from_csv
from query_engine import run_query_engine
from visualizer import visualize_graph


def get_data_path() -> str:
    """Returns the path to the CSV data file"""
    project_root = Path(__file__).parent.parent
    csv_path = project_root / "data" / "Supermarket_dataset_PAI.csv"
    return str(csv_path)


def display_loading_stats(graph: ItemGraph, num_transactions: int) -> None:
    """Print graph statistics after loading"""
    all_items = graph.get_all_items()
    all_edges = graph.get_all_edges()
    
    print("\n" + "=" * 60)
    print("Data Loading Complete")
    print("=" * 60)
    print(f"  Total transactions: {num_transactions:,}")
    print(f"  Total unique items: {len(all_items):,}")
    print(f"  Total item pairs: {len(all_edges):,}")
    
    if all_edges:
        total_frequency = sum(weight for _, _, weight in all_edges)
        max_frequency = max(weight for _, _, weight in all_edges)
        print(f"  Total co-occurrence frequency: {total_frequency:,}")
        print(f"  Maximum co-occurrence frequency: {max_frequency:,}")
    
    print("=" * 60)


def ask_visualization(graph: ItemGraph) -> None:
    """Ask user if they want to visualize the graph"""
    while True:
        response = input("\nWould you like to generate a graph visualization? (y/n): ").strip().lower()
        
        if response in ['y', 'yes']:
            try:
                top_n_str = input("Enter number of top edges to display (default 50): ").strip()
                top_n = int(top_n_str) if top_n_str else 50
                if top_n <= 0:
                    print("  ⚠️  Number must be greater than 0, using default value 50")
                    top_n = 50
            except ValueError:
                print("  ⚠️  Invalid input, using default value 50")
                top_n = 50
            
            print("\nGenerating visualization...")
            visualize_graph(graph, top_n_edges=top_n)
            break
        elif response in ['n', 'no']:
            print("Skipping visualization.")
            break
        else:
            print("  ❌ Please enter 'y' or 'n'")


def main():
    """Main entry point"""
    print("=" * 60)
    print("Supermarket Graph Algorithms Application")
    print("=" * 60)
    
    csv_path = get_data_path()
    print(f"\nLoading data from: {csv_path}")
    
    try:
        if not os.path.exists(csv_path):
            print(f"\n❌ Error: CSV file not found at {csv_path}")
            print("Please ensure the data file exists in the data/ directory.")
            sys.exit(1)
        
        data = load_transactions_from_csv(csv_path)
        if not data:
            print("\n❌ Error: CSV file is empty or contains no valid data")
            sys.exit(1)
        
        transactions = group_by_transaction(data)
        num_transactions = len(transactions)
        
        if num_transactions == 0:
            print("\n❌ Error: No valid transactions found in the CSV file")
            sys.exit(1)
        
        print("Building graph from transactions...")
        graph = load_and_build_graph(csv_path)
        
        if not graph.get_all_items():
            print("\n❌ Error: Graph is empty after loading data")
            sys.exit(1)
        
        display_loading_stats(graph, num_transactions)
        ask_visualization(graph)
        run_query_engine(graph)
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("Please check that the CSV file exists and the path is correct.")
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ Error: {e}")
        print("Please check that the CSV file has the correct format.")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Goodbye!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print("Please contact the administrator or check the logs.")
        sys.exit(1)


if __name__ == "__main__":
    main()

