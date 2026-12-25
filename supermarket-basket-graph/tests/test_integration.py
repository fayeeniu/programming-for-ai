"""
End-to-end integration tests with real dataset
"""
import unittest
import sys
import os
from pathlib import Path

# add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from graph import ItemGraph
from loader import load_and_build_graph, load_transactions_from_csv, group_by_transaction
from algorithms import (
    bfs_related_items,
    get_top_k_pairs,
    recommend_items,
    merge_sort_pairs
)


class TestEndToEndIntegration(unittest.TestCase):
    """End-to-end tests with real dataset"""
    
    @classmethod
    def setUpClass(cls):
        """Load dataset once before all tests"""
        project_root = Path(__file__).parent.parent
        cls.csv_path = project_root / "data" / "Supermarket_dataset_PAI.csv"
        
        if not cls.csv_path.exists():
            raise FileNotFoundError(
                f"Test dataset not found at {cls.csv_path}. "
                "Please ensure the CSV file exists in the data/ directory."
            )
        
        # load data and build graph
        print("\n" + "=" * 60)
        print("Loading actual dataset for integration tests...")
        print("=" * 60)
        cls.graph = load_and_build_graph(str(cls.csv_path))
        cls.data = load_transactions_from_csv(str(cls.csv_path))
        cls.transactions = group_by_transaction(cls.data)
        
        print(f"  Dataset loaded: {len(cls.data)} rows")
        print(f"  Transactions: {len(cls.transactions)}")
        print(f"  Graph nodes: {len(cls.graph.get_all_items())}")
        print(f"  Graph edges: {len(cls.graph.get_all_edges())}")
        print("=" * 60 + "\n")
    
    def test_data_loading(self):
        """Test CSV data loads correctly"""
        self.assertGreater(len(self.data), 0, "Dataset should not be empty")
        
        # check CSV format
        if self.data:
            first_row = self.data[0]
            self.assertIn('Member_number', first_row)
            self.assertIn('Date', first_row)
            self.assertIn('itemDescription', first_row)
    
    def test_transaction_grouping(self):
        """Test transactions are grouped correctly"""
        self.assertGreater(len(self.transactions), 0, "Should have at least one transaction")
        
        # check structure of first few transactions
        for (member, date), items in list(self.transactions.items())[:5]:
            self.assertIsInstance(member, str)
            self.assertIsInstance(date, str)
            self.assertIsInstance(items, list)
            self.assertGreater(len(items), 0)
    
    def test_graph_building(self):
        """Test building graph from transactions"""
        all_items = self.graph.get_all_items()
        all_edges = self.graph.get_all_edges()
        
        # graph shouldn't be empty
        self.assertGreater(len(all_items), 0, "Graph should have items")
        self.assertGreater(len(all_edges), 0, "Graph should have edges")
        
        # check edge structure
        for item1, item2, weight in all_edges[:10]:
            self.assertIn(item1, all_items)
            self.assertIn(item2, all_items)
            self.assertIsInstance(weight, int)
            self.assertGreater(weight, 0)
    
    def test_graph_statistics(self):
        """Test graph statistics look reasonable"""
        all_items = self.graph.get_all_items()
        all_edges = self.graph.get_all_edges()
        
        # should have decent amount of data
        self.assertGreater(len(all_items), 10, "Should have many unique items")
        self.assertGreater(len(all_edges), 10, "Should have many item pairs")
        
        # edge weights should be positive
        for _, _, weight in all_edges:
            self.assertGreater(weight, 0, "All edge weights should be positive")
        
        # calculate some stats
        total_frequency = sum(weight for _, _, weight in all_edges)
        max_frequency = max(weight for _, _, weight in all_edges)
        
        self.assertGreater(total_frequency, 0)
        self.assertGreater(max_frequency, 0)
        self.assertGreaterEqual(max_frequency, 1)
    
    def test_bfs_related_items_integration(self):
        """Test BFS with real data"""
        all_items = list(self.graph.get_all_items())
        if not all_items:
            self.skipTest("No items in graph")
        
        test_item = all_items[0]
        
        # test depth 1 first
        result_depth1 = bfs_related_items(self.graph, test_item, max_depth=1)
        self.assertIn(test_item, result_depth1)
        self.assertEqual(result_depth1[test_item], 0)
        
        # neighbors should be at distance 1
        neighbors = self.graph.get_neighbors(test_item)
        for neighbor in neighbors:
            if neighbor in result_depth1:
                self.assertEqual(result_depth1[neighbor], 1)
        
        # test depth 2
        result_depth2 = bfs_related_items(self.graph, test_item, max_depth=2)
        self.assertGreaterEqual(len(result_depth2), len(result_depth1))
        
        # distances should be correct
        for item, distance in result_depth2.items():
            self.assertGreaterEqual(distance, 0)
            self.assertLessEqual(distance, 2)
    
    def test_get_top_k_pairs_integration(self):
        """Test Top-K with real data"""
        all_edges = self.graph.get_all_edges()
        if not all_edges:
            self.skipTest("No edges in graph")
        
        k = min(10, len(all_edges))
        top_pairs = get_top_k_pairs(self.graph, k=k)
        
        # should return k pairs (or all if not enough edges)
        self.assertLessEqual(len(top_pairs), k)
        self.assertGreater(len(top_pairs), 0)
        
        # check sorted by frequency descending
        frequencies = [pair[2] for pair in top_pairs]
        for i in range(len(frequencies) - 1):
            self.assertGreaterEqual(
                frequencies[i], frequencies[i + 1],
                "Top-K pairs should be sorted in descending order by frequency"
            )
        
        # frequencies should be positive
        for item1, item2, freq in top_pairs:
            self.assertGreater(freq, 0)
            self.assertIn(item1, self.graph.get_all_items())
            self.assertIn(item2, self.graph.get_all_items())
    
    def test_recommend_items_integration(self):
        """Test recommendation with real data"""
        all_items = list(self.graph.get_all_items())
        if not all_items:
            self.skipTest("No items in graph")
        
        # find an item that has neighbors
        test_item = None
        for item in all_items[:20]:  # check first 20
            if self.graph.get_neighbors(item):
                test_item = item
                break
        
        if not test_item:
            self.skipTest("No items with neighbors found")
        
        # get recommendations
        top_n = 5
        recommendations = recommend_items(self.graph, test_item, top_n=top_n)
        
        # should have some results
        self.assertGreater(len(recommendations), 0)
        self.assertLessEqual(len(recommendations), top_n)
        
        # check sorted by frequency descending
        frequencies = [rec[1] for rec in recommendations]
        for i in range(len(frequencies) - 1):
            self.assertGreaterEqual(
                frequencies[i], frequencies[i + 1],
                "Recommendations should be sorted in descending order by frequency"
            )
        
        # frequencies should be positive
        for item, freq in recommendations:
            self.assertGreater(freq, 0)
            self.assertIn(item, self.graph.get_neighbors(test_item))
    
    def test_merge_sort_pairs_integration(self):
        """Test merge sort with real graph edges"""
        all_edges = self.graph.get_all_edges()
        if not all_edges:
            self.skipTest("No edges in graph")
        
        # test with first 20 edges
        test_edges = all_edges[:20]
        sorted_edges = merge_sort_pairs(test_edges)
        
        # should have same count
        self.assertEqual(len(sorted_edges), len(test_edges))
        
        # check sorted by frequency descending
        frequencies = [edge[2] for edge in sorted_edges]
        for i in range(len(frequencies) - 1):
            self.assertGreaterEqual(
                frequencies[i], frequencies[i + 1],
                "Merge sort should sort by frequency in descending order"
            )
    
    def test_end_to_end_query_flow(self):
        """Test full flow: load -> build -> query"""
        # simulate typical user workflow
        
        # graph already built in setUpClass
        self.assertIsNotNone(self.graph)
        all_items = self.graph.get_all_items()
        self.assertGreater(len(all_items), 0)
        
        # find a popular item (one with many neighbors)
        popular_item = None
        max_neighbors = 0
        for item in list(all_items)[:50]:  # check first 50
            neighbors = self.graph.get_neighbors(item)
            if len(neighbors) > max_neighbors:
                max_neighbors = len(neighbors)
                popular_item = item
        
        if not popular_item:
            self.skipTest("Could not find item with neighbors")
        
        # get recommendations
        recommendations = recommend_items(self.graph, popular_item, top_n=5)
        self.assertGreater(len(recommendations), 0)
        
        # get Top-K pairs
        top_pairs = get_top_k_pairs(self.graph, k=10)
        self.assertGreater(len(top_pairs), 0)
        
        # use BFS to find related items
        related_items = bfs_related_items(self.graph, popular_item, max_depth=2)
        self.assertIn(popular_item, related_items)
        self.assertGreater(len(related_items), 0)
        
        # check edge weights match recommendations
        if recommendations:
            top_recommended = recommendations[0][0]
            weight = self.graph.get_edge_weight(popular_item, top_recommended)
            self.assertGreater(weight, 0)
            self.assertEqual(weight, recommendations[0][1])
    
    def test_graph_consistency(self):
        """Test graph data is internally consistent"""
        all_items = self.graph.get_all_items()
        all_edges = self.graph.get_all_edges()
        
        # items in edges should exist in graph
        for item1, item2, weight in all_edges:
            self.assertIn(item1, all_items, f"Item {item1} should be in graph")
            self.assertIn(item2, all_items, f"Item {item2} should be in graph")
            self.assertGreater(weight, 0, "Edge weight should be positive")
            
            # get_edge_weight should match edge data
            retrieved_weight = self.graph.get_edge_weight(item1, item2)
            self.assertEqual(
                weight, retrieved_weight,
                f"Edge weight for ({item1}, {item2}) should match"
            )
        
        # check get_neighbors returns consistent data
        for item in list(all_items)[:20]:  # check first 20 items
            neighbors = self.graph.get_neighbors(item)
            for neighbor in neighbors:
                # if item has neighbor, there should be an edge
                weight = self.graph.get_edge_weight(item, neighbor)
                self.assertGreater(weight, 0)
                
                # undirected graph, neighbor should also have item as neighbor
                reverse_neighbors = self.graph.get_neighbors(neighbor)
                self.assertIn(item, reverse_neighbors)
    
    def test_edge_case_nonexistent_items(self):
        """Test algorithms handle nonexistent items"""
        nonexistent_item = "___NONEXISTENT_ITEM_NAME___"
        
        # BFS should return empty dict
        bfs_result = bfs_related_items(self.graph, nonexistent_item, max_depth=2)
        self.assertEqual(bfs_result, {})
        
        # recommendations should return empty list
        recommendations = recommend_items(self.graph, nonexistent_item, top_n=5)
        self.assertEqual(recommendations, [])
        
        # edge weight should be 0
        all_items = list(self.graph.get_all_items())
        if all_items:
            weight = self.graph.get_edge_weight(nonexistent_item, all_items[0])
            self.assertEqual(weight, 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)

