"""
Test suite for graph algorithms (BFS, Merge Sort, Top-K, Recommendation)
Simplified for assignment requirements
"""
import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from graph import ItemGraph

class TestBFS(unittest.TestCase):
    """Test suite for BFS (Breadth-First Search) algorithm"""
    
    def setUp(self):
        self.graph = ItemGraph()
    
    def test_bfs_basic_neighbors(self):
        """Test BFS finds direct neighbors (depth 1)"""
        from algorithms import bfs_related_items
        
        # bread -> {milk, eggs}
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'eggs'])
        
        result = bfs_related_items(self.graph, 'bread', max_depth=1)
        
        self.assertEqual(result['bread'], 0)
        self.assertEqual(result['milk'], 1)
        self.assertEqual(result['eggs'], 1)
    
    def test_bfs_transitive_neighbors(self):
        """Test BFS finds indirect neighbors (depth 2)"""
        from algorithms import bfs_related_items
        
        # bread -> milk -> cheese
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['milk', 'cheese'])
        
        result = bfs_related_items(self.graph, 'bread', max_depth=2)
        
        self.assertEqual(result['bread'], 0)
        self.assertEqual(result['milk'], 1)
        self.assertEqual(result['cheese'], 2)  # Indirect connection
    
    def test_bfs_empty_graph(self):
        """Test BFS on empty graph"""
        from algorithms import bfs_related_items
        
        # Empty graph - no transactions added
        result = bfs_related_items(self.graph, 'bread', max_depth=2)
        
        # Should return empty dictionary for empty graph
        self.assertEqual(result, {})
    
    def test_bfs_nonexistent_item(self):
        """Test BFS with non-existent start item"""
        from algorithms import bfs_related_items
        
        # Add some items but not the start item
        self.graph.add_transaction(['milk', 'eggs'])
        
        result = bfs_related_items(self.graph, 'nonexistent', max_depth=2)
        
        # Should return empty dictionary for non-existent item
        self.assertEqual(result, {})

class TestMergeSort(unittest.TestCase):
    """Test suite for custom Merge Sort implementation"""
    
    def test_merge_sort_logic(self):
        """Test that merge sort correctly sorts pairs by frequency (descending)"""
        from algorithms import merge_sort_pairs
        
        # Input: list of (item1, item2, frequency)
        pairs = [
            ('eggs', 'cheese', 3),
            ('bread', 'milk', 10),
            ('apple', 'banana', 1),
            ('butter', 'jam', 5)
        ]
        
        result = merge_sort_pairs(pairs)
        
        # Check order: 10 -> 5 -> 3 -> 1
        frequencies = [p[2] for p in result]
        self.assertEqual(frequencies, [10, 5, 3, 1])
    
    def test_merge_sort_empty_list(self):
        """Test merge sort on empty list"""
        from algorithms import merge_sort_pairs
        
        result = merge_sort_pairs([])
        self.assertEqual(result, [])
    
    def test_merge_sort_single_element(self):
        """Test merge sort on single element list"""
        from algorithms import merge_sort_pairs
        
        pairs = [('bread', 'milk', 5)]
        result = merge_sort_pairs(pairs)
        
        # Single element should remain unchanged
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], ('bread', 'milk', 5))

class TestTopKPairs(unittest.TestCase):
    """Test suite for finding top K frequent itemsets"""
    
    def setUp(self):
        self.graph = ItemGraph()

    def test_get_top_k_pairs(self):
        """Test getting top K pairs from graph"""
        from algorithms import get_top_k_pairs
        
        # bread-milk: 3 times
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'milk'])
        
        # bread-eggs: 2 times
        self.graph.add_transaction(['bread', 'eggs'])
        self.graph.add_transaction(['bread', 'eggs'])
        
        # milk-eggs: 1 time
        self.graph.add_transaction(['milk', 'eggs'])
        
        # Ask for Top 2
        result = get_top_k_pairs(self.graph, k=2)
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0][2], 3) # Rank 1
        self.assertEqual(result[1][2], 2) # Rank 2
    
    def test_get_top_k_pairs_empty_graph(self):
        """Test with empty graph"""
        from algorithms import get_top_k_pairs
        
        result = get_top_k_pairs(self.graph, k=2)
        self.assertEqual(result, [])

class TestRecommendation(unittest.TestCase):
    """Test suite for item recommendation"""
    
    def setUp(self):
        self.graph = ItemGraph()
        
    def test_recommend_items(self):
        """Test recommending items based on co-occurrence"""
        from algorithms import recommend_items
        
        # History:
        # Everyone who buys bread also buys milk (3 times)
        # Some people buy bread and eggs (1 time)
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'milk'])
        self.graph.add_transaction(['bread', 'eggs'])
        
        # Recommend for 'bread'
        result = recommend_items(self.graph, 'bread', top_n=2)
        
        # Should recommend milk first (freq 3), then eggs (freq 1)
        self.assertEqual(result[0][0], 'milk')
        self.assertEqual(result[0][1], 3)  # Verify frequency
        self.assertEqual(result[1][0], 'eggs')
        self.assertEqual(result[1][1], 1)  # Verify frequency
    
    def test_recommend_items_nonexistent_item(self):
        """Test recommendation for non-existent item"""
        from algorithms import recommend_items
        
        self.graph.add_transaction(['bread', 'milk'])
        
        result = recommend_items(self.graph, 'nonexistent', top_n=5)
        self.assertEqual(result, [])

if __name__ == '__main__':
    unittest.main()