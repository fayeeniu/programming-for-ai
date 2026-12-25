"""
Query Engine: CLI interface for supermarket item relationship queries
Provides interactive menu for querying item co-occurrence patterns
"""
from typing import List, Tuple
from graph import ItemGraph
from algorithms import (
    recommend_items,
    get_top_k_pairs,
    bfs_related_items
)


def query_recommendations(graph: ItemGraph, item: str, top_n: int = 10) -> None:
    """Show top items frequently bought with the given item"""
    print(f"\nQuery item: {item}")
    print(f"Displaying top {top_n} items most frequently purchased together:\n")
    
    recommendations = recommend_items(graph, item, top_n)
    
    if not recommendations:
        print(f"  ❌ Item '{item}' not found or has no related items")
        return
    
    print(f"  {'Rank':<6} {'Item Name':<30} {'Frequency':<10}")
    print("  " + "-" * 50)
    
    for idx, (recommended_item, frequency) in enumerate(recommendations, 1):
        print(f"  {idx:<6} {recommended_item:<30} {frequency:<10}")


def query_top_k_pairs(graph: ItemGraph, k: int) -> None:
    """Show top k most frequent item pairs"""
    print(f"\nQuery Top-{k} most frequent item pairs:\n")
    
    top_pairs = get_top_k_pairs(graph, k)
    
    if not top_pairs:
        print("  ❌ No item pair data in the graph")
        return
    
    print(f"  {'Rank':<6} {'Item 1':<25} {'Item 2':<25} {'Frequency':<10}")
    print("  " + "-" * 70)
    
    for idx, (item1, item2, frequency) in enumerate(top_pairs, 1):
        print(f"  {idx:<6} {item1:<25} {item2:<25} {frequency:<10}")


def query_pair_frequency(graph: ItemGraph, item1: str, item2: str) -> None:
    """Check how often two items are bought together"""
    print(f"\nQuery item pair: {item1} <-> {item2}\n")
    
    frequency = graph.get_edge_weight(item1, item2)
    
    if frequency == 0:
        print(f"  ❌ Items '{item1}' and '{item2}' have no co-purchase records")
        print(f"     Hint: Please verify item names are correct, or these items are indeed not related")
    else:
        print(f"  ✓ Co-occurrence frequency: {frequency}")
        print(f"  ✓ Note: '{item1}' and '{item2}' were purchased together in {frequency} transaction(s)")


def query_bfs_related(graph: ItemGraph, start_item: str, max_depth: int) -> None:
    """BFS to find related items within max_depth"""
    print(f"\nBFS Query: Find items related to '{start_item}' (max depth: {max_depth})\n")
    
    related_items = bfs_related_items(graph, start_item, max_depth)
    
    if not related_items:
        print(f"  ❌ Item '{start_item}' not found or graph has no data")
        return
    
    # group by distance for display
    items_by_distance = {}
    for item, distance in related_items.items():
        if distance not in items_by_distance:
            items_by_distance[distance] = []
        items_by_distance[distance].append(item)
    
    for distance in sorted(items_by_distance.keys()):
        items = items_by_distance[distance]
        print(f"  Distance {distance}: {', '.join(sorted(items))}")
        print()


def display_menu() -> None:
    """Show the menu"""
    print("\n" + "=" * 60)
    print("Supermarket Item Relationship Query System")
    print("=" * 60)
    print("1. Query items most frequently purchased with a given item")
    print("2. Query Top-K most frequent item pairs")
    print("3. Query if two items are frequently purchased together")
    print("4. BFS Query: Find related items")
    print("5. Display graph statistics")
    print("6. Exit")
    print("=" * 60)


def display_graph_stats(graph: ItemGraph) -> None:
    """Show graph stats"""
    all_items = graph.get_all_items()
    all_edges = graph.get_all_edges()
    
    print("\nGraph Statistics:")
    print("-" * 40)
    print(f"  Total items: {len(all_items)}")
    print(f"  Total item pairs: {len(all_edges)}")
    
    if all_edges:
        total_frequency = sum(weight for _, _, weight in all_edges)
        max_frequency = max(weight for _, _, weight in all_edges)
        print(f"  Total co-occurrence frequency: {total_frequency}")
        print(f"  Maximum co-occurrence frequency: {max_frequency}")
    
    print()


def validate_item_exists(graph: ItemGraph, item: str) -> bool:
    """Check if item exists in graph"""
    return item in graph.get_all_items()


def get_user_input(prompt: str, validator=None, error_msg: str = None) -> str:
    """Get user input with optional validation"""
    while True:
        user_input = input(prompt).strip()
        if not user_input:
            print("  ❌ Input cannot be empty, please try again")
            continue
        
        if validator is None or validator(user_input):
            return user_input
        
        if error_msg:
            print(f"  ❌ {error_msg}")


def run_query_engine(graph: ItemGraph) -> None:
    """Main CLI loop"""
    print("\nWelcome to the Supermarket Item Relationship Query System!")
    
    while True:
        display_menu()
        
        try:
            choice = input("\nPlease select a function (1-6): ").strip()
            
            if choice == '1':
                item = get_user_input("Enter item name: ").strip()
                try:
                    top_n_str = input("Enter number of results to display (default 10): ").strip()
                    top_n = int(top_n_str) if top_n_str else 10
                    if top_n <= 0:
                        print("  ❌ Number must be greater than 0, using default value 10")
                        top_n = 10
                except ValueError:
                    print("  ❌ Invalid input, using default value 10")
                    top_n = 10
                
                query_recommendations(graph, item, top_n)
                
            elif choice == '2':
                try:
                    k_str = input("Enter K value (display Top-K pairs): ").strip()
                    k = int(k_str)
                    if k <= 0:
                        print("  ❌ K value must be greater than 0")
                        continue
                except ValueError:
                    print("  ❌ Invalid input, please enter a positive integer")
                    continue
                
                query_top_k_pairs(graph, k)
                
            elif choice == '3':
                item1 = get_user_input("Enter first item name: ").strip()
                item2 = get_user_input("Enter second item name: ").strip()
                
                query_pair_frequency(graph, item1, item2)
                
            elif choice == '4':
                start_item = get_user_input("Enter starting item name: ").strip()
                try:
                    depth_str = input("Enter max depth (default 2): ").strip()
                    max_depth = int(depth_str) if depth_str else 2
                    if max_depth < 0:
                        print("  ❌ Depth must be >= 0, using default value 2")
                        max_depth = 2
                except ValueError:
                    print("  ❌ Invalid input, using default value 2")
                    max_depth = 2
                
                query_bfs_related(graph, start_item, max_depth)
                
            elif choice == '5':
                display_graph_stats(graph)
                
            elif choice == '6':
                print("\nThank you for using the system. Goodbye!\n")
                break
                
            else:
                print("  ❌ Invalid choice, please enter a number between 1-6")
            
            input("\nPress Enter to continue...")
            
        except KeyboardInterrupt:
            print("\n\nProgram interrupted. Goodbye!\n")
            break
        except Exception as e:
            print(f"\n  ❌ Error occurred: {e}")
            print("  Please try again or contact administrator")
            input("\nPress Enter to continue...")

