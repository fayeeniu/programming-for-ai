"""
Test suite for ItemGraph class
Using TDD approach: write tests first, then implement
"""
import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from graph import ItemGraph


class TestItemGraph(unittest.TestCase):
    """Test suite for ItemGraph class"""
    
    def setUp(self):
        """Initialize before each test"""
        self.graph = ItemGraph()
    
    def test_empty_graph_initialization(self):
        """Test empty graph initialization"""
        # Empty graph should have no nodes and edges
        self.assertEqual(len(self.graph.get_all_items()), 0)
        self.assertEqual(len(self.graph.get_all_edges()), 0)
    
    def test_add_transaction_single_item(self):
        """Test adding single item transaction (should not create edges)"""
        self.graph.add_transaction(['bread'])
        
        # Should have one node
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 1)
        self.assertIn('bread', items)
        
        # But should have no edges (single item cannot form co-occurrence relationship)
        edges = self.graph.get_all_edges()
        self.assertEqual(len(edges), 0)
        
        # Querying neighbors should return empty
        neighbors = self.graph.get_neighbors('bread')
        self.assertEqual(len(neighbors), 0)
    
    def test_add_transaction_two_items(self):
        """Test adding transaction with two items"""
        self.graph.add_transaction(['bread', 'milk'])
        
        # Should have two nodes
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 2)
        self.assertIn('bread', items)
        self.assertIn('milk', items)
        
        # Should have one edge with weight 1
        weight = self.graph.get_edge_weight('bread', 'milk')
        self.assertEqual(weight, 1)
        
        # Undirected graph, reverse query should get same weight
        weight_reverse = self.graph.get_edge_weight('milk', 'bread')
        self.assertEqual(weight_reverse, 1)
        
        # bread's neighbors should include milk
        neighbors_bread = self.graph.get_neighbors('bread')
        self.assertIn('milk', neighbors_bread)
        self.assertEqual(len(neighbors_bread), 1)
        
        # milk's neighbors should include bread
        neighbors_milk = self.graph.get_neighbors('milk')
        self.assertIn('bread', neighbors_milk)
        self.assertEqual(len(neighbors_milk), 1)
    
    def test_add_transaction_three_items(self):
        """Test adding transaction with three items (should create 3 edges)"""
        self.graph.add_transaction(['bread', 'milk', 'eggs'])
        
        # Should have three nodes
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 3)
        
        # Should have three edges: bread-milk, bread-eggs, milk-eggs
        edges = self.graph.get_all_edges()
        self.assertEqual(len(edges), 3)
        
        # Verify each edge has weight 1
        self.assertEqual(self.graph.get_edge_weight('bread', 'milk'), 1)
        self.assertEqual(self.graph.get_edge_weight('bread', 'eggs'), 1)
        self.assertEqual(self.graph.get_edge_weight('milk', 'eggs'), 1)
        
        # Verify neighbors for each node
        self.assertEqual(len(self.graph.get_neighbors('bread')), 2)
        self.assertEqual(len(self.graph.get_neighbors('milk')), 2)
        self.assertEqual(len(self.graph.get_neighbors('eggs')), 2)
    
    def test_add_transaction_duplicate_items(self):
        """Test transaction with duplicate items (should deduplicate)"""
        self.graph.add_transaction(['bread', 'milk', 'bread'])
        
        # Should have only two nodes (deduplicated)
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 2)
        
        # Should have only one edge (bread-milk) with weight 1
        weight = self.graph.get_edge_weight('bread', 'milk')
        self.assertEqual(weight, 1)
    
    def test_add_multiple_transactions(self):
        """Test adding multiple transactions"""
        # First transaction
        self.graph.add_transaction(['bread', 'milk'])
        
        # Second transaction (with new items)
        self.graph.add_transaction(['bread', 'eggs'])
        
        # Should have three nodes
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 3)
        
        # bread-milk weight is 1
        self.assertEqual(self.graph.get_edge_weight('bread', 'milk'), 1)
        
        # bread-eggs weight is 1
        self.assertEqual(self.graph.get_edge_weight('bread', 'eggs'), 1)
        
        # milk-eggs should not exist (no co-occurrence)
        self.assertEqual(self.graph.get_edge_weight('milk', 'eggs'), 0)
    
    def test_edge_weight_accumulation(self):
        """Test edge weight accumulation (same item pair co-occurs multiple times)"""
        # Add same transaction multiple times
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'milk'])
        
        # Weight should accumulate to 3
        weight = self.graph.get_edge_weight('bread', 'milk')
        self.assertEqual(weight, 3)
        
        # Reverse query should get same result
        weight_reverse = self.graph.get_edge_weight('milk', 'bread')
        self.assertEqual(weight_reverse, 3)
    
    def test_add_edge_directly(self):
        """Test adding edge directly"""
        self.graph.add_edge('apple', 'banana')
        
        # Should have two nodes
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 2)
        
        # Weight should be 1
        self.assertEqual(self.graph.get_edge_weight('apple', 'banana'), 1)
        
        # Multiple additions should accumulate
        self.graph.add_edge('apple', 'banana')
        self.assertEqual(self.graph.get_edge_weight('apple', 'banana'), 2)
    
    def test_get_edge_weight_nonexistent(self):
        """Test querying weight of non-existent edge"""
        # Querying non-existent edge should return 0
        weight = self.graph.get_edge_weight('item1', 'item2')
        self.assertEqual(weight, 0)
        
        # Querying non-existent node should also return 0
        self.graph.add_transaction(['bread'])
        weight = self.graph.get_edge_weight('bread', 'nonexistent')
        self.assertEqual(weight, 0)
    
    def test_get_neighbors_nonexistent_item(self):
        """Test querying neighbors of non-existent item"""
        neighbors = self.graph.get_neighbors('nonexistent')
        self.assertEqual(len(neighbors), 0)
        self.assertEqual(neighbors, set())
    
    def test_get_all_items(self):
        """Test getting all item nodes"""
        # Empty graph
        items = self.graph.get_all_items()
        self.assertEqual(items, set())
        
        # Add some transactions
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['eggs', 'cheese'])
        
        items = self.graph.get_all_items()
        self.assertEqual(items, {'bread', 'milk', 'eggs', 'cheese'})
        self.assertEqual(len(items), 4)
    
    def test_get_all_edges(self):
        """Test getting all edges and their weights"""
        # Empty graph
        edges = self.graph.get_all_edges()
        self.assertEqual(len(edges), 0)
        
        # Add transactions
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'eggs'])
        
        edges = self.graph.get_all_edges()
        self.assertEqual(len(edges), 2)
        
        # Verify edge content (should be tuple list or dict)
        # Assume return format is [(item1, item2, weight), ...] or similar
        edge_dict = {}
        for edge in edges:
            if isinstance(edge, tuple) and len(edge) == 3:
                item1, item2, weight = edge
                # Normalize edge (undirected graph, unified order)
                key = tuple(sorted([item1, item2]))
                edge_dict[key] = weight
        
        # Verify edges exist
        self.assertIn(('bread', 'milk'), edge_dict)
        self.assertIn(('bread', 'eggs'), edge_dict)
        self.assertEqual(edge_dict[('bread', 'milk')], 1)
        self.assertEqual(edge_dict[('bread', 'eggs')], 1)
    
    def test_complex_transaction_scenario(self):
        """Test complex scenario: multiple transactions with weight accumulation"""
        # Scenario: multiple transactions, some items repeat
        self.graph.add_transaction(['bread', 'milk', 'eggs'])
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['milk', 'cheese'])
        self.graph.add_transaction(['bread', 'eggs', 'butter'])
        
        # Verify nodes
        items = self.graph.get_all_items()
        expected_items = {'bread', 'milk', 'eggs', 'cheese', 'butter'}
        self.assertEqual(items, expected_items)
        
        # Verify edge weights
        # bread-milk: appears in transaction 1 and 2, weight=2
        self.assertEqual(self.graph.get_edge_weight('bread', 'milk'), 2)
        
        # bread-eggs: appears in transaction 1 and 4, weight=2
        self.assertEqual(self.graph.get_edge_weight('bread', 'eggs'), 2)
        
        # milk-eggs: only in transaction 1, weight=1
        self.assertEqual(self.graph.get_edge_weight('milk', 'eggs'), 1)
        
        # milk-cheese: only in transaction 3, weight=1
        self.assertEqual(self.graph.get_edge_weight('milk', 'cheese'), 1)
        
        # bread-butter: only in transaction 4, weight=1
        self.assertEqual(self.graph.get_edge_weight('bread', 'butter'), 1)
        
        # eggs-butter: only in transaction 4, weight=1
        self.assertEqual(self.graph.get_edge_weight('eggs', 'butter'), 1)
        
        # Verify neighbors
        bread_neighbors = self.graph.get_neighbors('bread')
        self.assertEqual(len(bread_neighbors), 3)  # milk, eggs, butter
        self.assertIn('milk', bread_neighbors)
        self.assertIn('eggs', bread_neighbors)
        self.assertIn('butter', bread_neighbors)
    
    def test_empty_transaction(self):
        """Test adding empty transaction (edge case)"""
        self.graph.add_transaction([])
        
        # Should have no nodes and edges
        self.assertEqual(len(self.graph.get_all_items()), 0)
        self.assertEqual(len(self.graph.get_all_edges()), 0)
    
    def test_get_neighbors_returns_set(self):
        """Test that get_neighbors returns set type"""
        self.graph.add_transaction(['bread', 'milk', 'eggs'])
        
        neighbors = self.graph.get_neighbors('bread')
        # Should be set type
        self.assertIsInstance(neighbors, set)
        self.assertEqual(neighbors, {'milk', 'eggs'})


if __name__ == '__main__':
    unittest.main()

