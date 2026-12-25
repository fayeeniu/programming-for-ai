"""
ItemGraph: Weighted undirected graph data structure
Used to represent co-occurrence relationships between supermarket items

Nodes: Item names (strings)
Edges: Item co-occurrence relationships (undirected edges)
Edge weights: Frequency of items purchased together
"""
from collections import defaultdict
from typing import Set, List, Tuple


class ItemGraph:
    """
    Weighted undirected graph for representing co-occurrence relationships between items
    
    Uses adjacency dictionary for storage:
    - self.adjacency: {item: {neighbor: weight, ...}, ...}
    """
    
    def __init__(self):
        """
        Initialize an empty graph
        Uses defaultdict(dict) to store adjacency relationships
        """
        self.adjacency = defaultdict(dict)  # {item: {neighbor: weight, ...}}
    
    def add_transaction(self, items_list: List[str]) -> None:
        """
        Add a transaction and automatically update edge weights for all item pairs
        
        For items in the transaction, pairs are created and co-occurrence count increases by 1
        Example: ['bread', 'milk', 'eggs'] will create:
        - bread-milk (weight=1)
        - bread-eggs (weight=1)
        - milk-eggs (weight=1)
        
        Args:
            items_list: List of items in the transaction
        """
        if not items_list:
            return
        
        # Deduplicate to avoid issues with repeated items in the same transaction
        unique_items = list(set(items_list))
        
        # If only one item, add node only, don't create edges
        if len(unique_items) == 1:
            item = unique_items[0]
            # Ensure node exists (even if it has no neighbors)
            if item not in self.adjacency:
                self.adjacency[item] = {}
            return
        
        # Pair items and update edge weights
        for i in range(len(unique_items)):
            for j in range(i + 1, len(unique_items)):
                item1 = unique_items[i]
                item2 = unique_items[j]
                self.add_edge(item1, item2)
    
    def add_edge(self, item1: str, item2: str) -> None:
        """
        Increase co-occurrence count between two items (edge weight +1)
        
        Since this is an undirected graph, need to update both item1->item2 and item2->item1
        
        Args:
            item1: First item
            item2: Second item
        """
        if item1 == item2:
            return  # Self-loops not allowed
        
        # Update edge weight for item1 -> item2
        if item2 not in self.adjacency[item1]:
            self.adjacency[item1][item2] = 0
        self.adjacency[item1][item2] += 1
        
        # Update edge weight for item2 -> item1 (undirected graph)
        if item1 not in self.adjacency[item2]:
            self.adjacency[item2][item1] = 0
        self.adjacency[item2][item1] += 1
    
    def get_edge_weight(self, item1: str, item2: str) -> int:
        """
        Get edge weight between two items (co-occurrence frequency)
        
        Args:
            item1: First item
            item2: Second item
        
        Returns:
            Edge weight (co-occurrence count), returns 0 if edge doesn't exist
        """
        if item1 not in self.adjacency:
            return 0
        
        return self.adjacency[item1].get(item2, 0)
    
    def get_neighbors(self, item: str) -> Set[str]:
        """
        Get all items that are purchased together with the given item (neighbor nodes)
        
        Args:
            item: Item name
        
        Returns:
            Set of neighbor items, returns empty set if item doesn't exist
        """
        if item not in self.adjacency:
            return set()
        
        return set(self.adjacency[item].keys())
    
    def get_all_items(self) -> Set[str]:
        """
        Get all item nodes in the graph
        
        Returns:
            Set of all item names
        """
        return set(self.adjacency.keys())
    
    def get_all_edges(self) -> List[Tuple[str, str, int]]:
        """
        Get all edges and their weights in the graph
        
        Since this is an undirected graph, each edge is returned only once
        (using sorted item pairs to avoid duplicates)
        
        Returns:
            List of edges, each element is a (item1, item2, weight) tuple
            where item1 < item2 (sorted lexicographically) to avoid duplicates
        """
        edges = []
        seen_pairs = set()
        
        for item1 in self.adjacency:
            for item2, weight in self.adjacency[item1].items():
                # Use sorted tuple as key to avoid duplicate edges
                pair = tuple(sorted([item1, item2]))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    edges.append((pair[0], pair[1], weight))
        
        return edges

