"""
Test suite for CSV data loading and processing
Tests for loading CSV files, grouping transactions, and building graphs
Using TDD approach: write tests first, then implement
"""
import unittest
import sys
import os
import csv
import tempfile
from collections import defaultdict

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from graph import ItemGraph


class TestCSVLoading(unittest.TestCase):
    """Test suite for CSV file loading functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    
    def test_load_csv_basic_format(self):
        """Test loading CSV file with correct format (Member_number, Date, itemDescription)"""
        # This test assumes loader.py will have load_transactions_from_csv function
        # For now, we'll test the expected behavior
        
        csv_path = os.path.join(self.test_data_dir, 'Supermarket_dataset_PAI.csv')
        
        # Check if file exists
        self.assertTrue(os.path.exists(csv_path), "CSV file should exist")
        
        # Read and verify CSV format
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            first_row = next(reader)
            
            # Verify CSV has required columns
            self.assertIn('Member_number', first_row)
            self.assertIn('Date', first_row)
            self.assertIn('itemDescription', first_row)
    
    def test_load_csv_empty_file(self):
        """Test loading empty CSV file (edge case)"""
        # Create temporary empty CSV file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('Member_number,Date,itemDescription\n')
            temp_path = f.name
        
        try:
            # Read empty CSV
            with open(temp_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                self.assertEqual(len(rows), 0, "Empty CSV should return no rows")
        finally:
            os.unlink(temp_path)
    
    def test_load_csv_single_row(self):
        """Test loading CSV file with single data row (edge case)"""
        # Create temporary CSV with single row
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('Member_number,Date,itemDescription\n')
            f.write('1808,21-07-2015,tropical fruit\n')
            temp_path = f.name
        
        try:
            # Read CSV
            with open(temp_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                self.assertEqual(len(rows), 1, "Should have one row")
                self.assertEqual(rows[0]['Member_number'], '1808')
                self.assertEqual(rows[0]['Date'], '21-07-2015')
                self.assertEqual(rows[0]['itemDescription'], 'tropical fruit')
        finally:
            os.unlink(temp_path)
    
    def test_load_csv_multiple_rows(self):
        """Test loading CSV file with multiple rows"""
        # Create temporary CSV with multiple rows
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('Member_number,Date,itemDescription\n')
            f.write('1808,21-07-2015,tropical fruit\n')
            f.write('1808,21-07-2015,whole milk\n')
            f.write('2552,05-01-2015,whole milk\n')
            f.write('2552,05-01-2015,bread\n')
            temp_path = f.name
        
        try:
            # Read CSV
            with open(temp_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                self.assertEqual(len(rows), 4, "Should have four rows")
        finally:
            os.unlink(temp_path)


class TestTransactionGrouping(unittest.TestCase):
    """Test suite for grouping CSV rows into transactions"""
    
    def test_group_by_transaction_single_transaction(self):
        """Test grouping single transaction (same Member_number and Date)"""
        # Simulate CSV data
        data = [
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'tropical fruit'},
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'whole milk'},
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'bread'},
        ]
        
        # Group by transaction (Member_number, Date)
        transactions = defaultdict(list)
        for row in data:
            key = (row['Member_number'], row['Date'])
            transactions[key].append(row['itemDescription'])
        
        # Should have one transaction
        self.assertEqual(len(transactions), 1)
        
        # Transaction should have 3 items
        transaction_key = ('1808', '21-07-2015')
        self.assertIn(transaction_key, transactions)
        self.assertEqual(len(transactions[transaction_key]), 3)
        self.assertIn('tropical fruit', transactions[transaction_key])
        self.assertIn('whole milk', transactions[transaction_key])
        self.assertIn('bread', transactions[transaction_key])
    
    def test_group_by_transaction_multiple_transactions(self):
        """Test grouping multiple transactions"""
        # Simulate CSV data with multiple transactions
        data = [
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'tropical fruit'},
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'whole milk'},
            {'Member_number': '2552', 'Date': '05-01-2015', 'itemDescription': 'bread'},
            {'Member_number': '2552', 'Date': '05-01-2015', 'itemDescription': 'eggs'},
            {'Member_number': '1808', 'Date': '22-07-2015', 'itemDescription': 'chocolate'},
        ]
        
        # Group by transaction
        transactions = defaultdict(list)
        for row in data:
            key = (row['Member_number'], row['Date'])
            transactions[key].append(row['itemDescription'])
        
        # Should have 3 transactions
        self.assertEqual(len(transactions), 3)
        
        # Verify each transaction
        self.assertEqual(len(transactions[('1808', '21-07-2015')]), 2)
        self.assertEqual(len(transactions[('2552', '05-01-2015')]), 2)
        self.assertEqual(len(transactions[('1808', '22-07-2015')]), 1)
    
    def test_group_by_transaction_same_member_different_dates(self):
        """Test that same member with different dates creates separate transactions"""
        data = [
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'tropical fruit'},
            {'Member_number': '1808', 'Date': '22-07-2015', 'itemDescription': 'whole milk'},
        ]
        
        transactions = defaultdict(list)
        for row in data:
            key = (row['Member_number'], row['Date'])
            transactions[key].append(row['itemDescription'])
        
        # Should have 2 separate transactions
        self.assertEqual(len(transactions), 2)
        self.assertIn(('1808', '21-07-2015'), transactions)
        self.assertIn(('1808', '22-07-2015'), transactions)
    
    def test_group_by_transaction_same_date_different_members(self):
        """Test that same date with different members creates separate transactions"""
        data = [
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'tropical fruit'},
            {'Member_number': '2552', 'Date': '21-07-2015', 'itemDescription': 'whole milk'},
        ]
        
        transactions = defaultdict(list)
        for row in data:
            key = (row['Member_number'], row['Date'])
            transactions[key].append(row['itemDescription'])
        
        # Should have 2 separate transactions
        self.assertEqual(len(transactions), 2)
        self.assertIn(('1808', '21-07-2015'), transactions)
        self.assertIn(('2552', '21-07-2015'), transactions)
    
    def test_group_by_transaction_duplicate_items(self):
        """Test handling duplicate items in same transaction"""
        data = [
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'tropical fruit'},
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'tropical fruit'},
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'whole milk'},
        ]
        
        transactions = defaultdict(list)
        for row in data:
            key = (row['Member_number'], row['Date'])
            transactions[key].append(row['itemDescription'])
        
        # Should have one transaction with 3 items (including duplicate)
        transaction_key = ('1808', '21-07-2015')
        self.assertEqual(len(transactions[transaction_key]), 3)
        # Note: Deduplication should happen in graph building, not here


class TestGraphBuilding(unittest.TestCase):
    """Test suite for building graph from transactions"""
    
    def setUp(self):
        """Initialize before each test"""
        self.graph = ItemGraph()
    
    def test_build_graph_from_single_transaction(self):
        """Test building graph from single transaction"""
        transaction = ['tropical fruit', 'whole milk', 'bread']
        
        self.graph.add_transaction(transaction)
        
        # Should have 3 nodes
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 3)
        self.assertIn('tropical fruit', items)
        self.assertIn('whole milk', items)
        self.assertIn('bread', items)
        
        # Should have 3 edges (all pairs)
        edges = self.graph.get_all_edges()
        self.assertEqual(len(edges), 3)
        
        # Verify edge weights
        self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'whole milk'), 1)
        self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'bread'), 1)
        self.assertEqual(self.graph.get_edge_weight('whole milk', 'bread'), 1)
    
    def test_build_graph_from_multiple_transactions(self):
        """Test building graph from multiple transactions"""
        transactions = [
            ['tropical fruit', 'whole milk'],
            ['whole milk', 'bread'],
            ['tropical fruit', 'bread', 'eggs'],
        ]
        
        for transaction in transactions:
            self.graph.add_transaction(transaction)
        
        # Should have 4 nodes
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 4)
        
        # tropical fruit - whole milk: appears in transaction 1, weight=1
        self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'whole milk'), 1)
        
        # whole milk - bread: appears in transaction 2, weight=1
        self.assertEqual(self.graph.get_edge_weight('whole milk', 'bread'), 1)
        
        # tropical fruit - bread: appears in transaction 3, weight=1
        self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'bread'), 1)
        
        # tropical fruit - eggs: appears in transaction 3, weight=1
        self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'eggs'), 1)
        
        # bread - eggs: appears in transaction 3, weight=1
        self.assertEqual(self.graph.get_edge_weight('bread', 'eggs'), 1)
    
    def test_build_graph_weight_accumulation(self):
        """Test that repeated co-occurrences accumulate edge weights"""
        transactions = [
            ['bread', 'milk'],
            ['bread', 'milk'],
            ['bread', 'milk'],
        ]
        
        for transaction in transactions:
            self.graph.add_transaction(transaction)
        
        # bread-milk should have weight 3
        self.assertEqual(self.graph.get_edge_weight('bread', 'milk'), 3)
    
    def test_build_graph_from_empty_transaction(self):
        """Test building graph from empty transaction (edge case)"""
        transaction = []
        
        self.graph.add_transaction(transaction)
        
        # Should have no nodes or edges
        self.assertEqual(len(self.graph.get_all_items()), 0)
        self.assertEqual(len(self.graph.get_all_edges()), 0)
    
    def test_build_graph_from_single_item_transaction(self):
        """Test building graph from transaction with single item (edge case)"""
        transaction = ['tropical fruit']
        
        self.graph.add_transaction(transaction)
        
        # Should have one node
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 1)
        self.assertIn('tropical fruit', items)
        
        # But should have no edges
        edges = self.graph.get_all_edges()
        self.assertEqual(len(edges), 0)
    
    def test_build_graph_from_actual_csv_format(self):
        """Test building graph from actual CSV data format"""
        # Simulate actual CSV data structure
        csv_data = [
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'tropical fruit'},
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'whole milk'},
            {'Member_number': '1808', 'Date': '21-07-2015', 'itemDescription': 'bread'},
            {'Member_number': '2552', 'Date': '05-01-2015', 'itemDescription': 'whole milk'},
            {'Member_number': '2552', 'Date': '05-01-2015', 'itemDescription': 'bread'},
        ]
        
        # Group into transactions
        transactions_dict = defaultdict(list)
        for row in csv_data:
            key = (row['Member_number'], row['Date'])
            transactions_dict[key].append(row['itemDescription'])
        
        # Build graph from transactions
        for transaction_items in transactions_dict.values():
            self.graph.add_transaction(transaction_items)
        
        # Verify graph structure
        items = self.graph.get_all_items()
        self.assertIn('tropical fruit', items)
        self.assertIn('whole milk', items)
        self.assertIn('bread', items)
        
        # Transaction 1: tropical fruit, whole milk, bread (3 edges)
        # Transaction 2: whole milk, bread (1 edge)
        # whole milk - bread should appear in both transactions, weight=2
        self.assertEqual(self.graph.get_edge_weight('whole milk', 'bread'), 2)
        
        # tropical fruit - whole milk: only in transaction 1, weight=1
        self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'whole milk'), 1)
        
        # tropical fruit - bread: only in transaction 1, weight=1
        self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'bread'), 1)
    
    def test_build_graph_handles_duplicate_items_in_transaction(self):
        """Test that duplicate items in same transaction are handled correctly"""
        # Transaction with duplicate items
        transaction = ['bread', 'milk', 'bread', 'eggs']
        
        self.graph.add_transaction(transaction)
        
        # Should deduplicate: bread, milk, eggs (3 unique items)
        items = self.graph.get_all_items()
        self.assertEqual(len(items), 3)
        
        # Should have 3 edges: bread-milk, bread-eggs, milk-eggs
        edges = self.graph.get_all_edges()
        self.assertEqual(len(edges), 3)
        
        # Each edge should have weight 1 (not 2 for bread-milk)
        self.assertEqual(self.graph.get_edge_weight('bread', 'milk'), 1)
        self.assertEqual(self.graph.get_edge_weight('bread', 'eggs'), 1)
        self.assertEqual(self.graph.get_edge_weight('milk', 'eggs'), 1)


class TestIntegrationCSVToGraph(unittest.TestCase):
    """Integration tests: CSV loading -> Transaction grouping -> Graph building"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.graph = ItemGraph()
    
    def test_integration_small_csv(self):
        """Integration test: Load small CSV, group transactions, build graph"""
        # Create temporary CSV file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('Member_number,Date,itemDescription\n')
            f.write('1808,21-07-2015,tropical fruit\n')
            f.write('1808,21-07-2015,whole milk\n')
            f.write('1808,21-07-2015,bread\n')
            f.write('2552,05-01-2015,whole milk\n')
            f.write('2552,05-01-2015,bread\n')
            temp_path = f.name
        
        try:
            # Step 1: Load CSV
            with open(temp_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                csv_data = list(reader)
            
            self.assertEqual(len(csv_data), 5)
            
            # Step 2: Group into transactions
            transactions_dict = defaultdict(list)
            for row in csv_data:
                key = (row['Member_number'], row['Date'])
                transactions_dict[key].append(row['itemDescription'])
            
            self.assertEqual(len(transactions_dict), 2)
            
            # Step 3: Build graph
            for transaction_items in transactions_dict.values():
                self.graph.add_transaction(transaction_items)
            
            # Verify final graph
            items = self.graph.get_all_items()
            self.assertEqual(len(items), 3)
            self.assertIn('tropical fruit', items)
            self.assertIn('whole milk', items)
            self.assertIn('bread', items)
            
            # Verify edge weights
            self.assertEqual(self.graph.get_edge_weight('whole milk', 'bread'), 2)
            self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'whole milk'), 1)
            self.assertEqual(self.graph.get_edge_weight('tropical fruit', 'bread'), 1)
        finally:
            os.unlink(temp_path)
    
    def test_integration_empty_csv(self):
        """Integration test: Empty CSV should produce empty graph"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write('Member_number,Date,itemDescription\n')
            temp_path = f.name
        
        try:
            # Load CSV
            with open(temp_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                csv_data = list(reader)
            
            # Group transactions
            transactions_dict = defaultdict(list)
            for row in csv_data:
                key = (row['Member_number'], row['Date'])
                transactions_dict[key].append(row['itemDescription'])
            
            # Build graph
            for transaction_items in transactions_dict.values():
                self.graph.add_transaction(transaction_items)
            
            # Graph should be empty
            self.assertEqual(len(self.graph.get_all_items()), 0)
            self.assertEqual(len(self.graph.get_all_edges()), 0)
        finally:
            os.unlink(temp_path)


if __name__ == '__main__':
    unittest.main()

