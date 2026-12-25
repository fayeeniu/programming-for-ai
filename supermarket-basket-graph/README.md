# Supermarket Basket Graph

Supermarket basket analysis system using graph algorithms to analyze customer purchasing patterns and discover item associations.

![Graph Visualization](item_network_graph.png)
*(The system generates a visualization of item co-occurrences like the one above)*

## Features

- **Graph Data Structure**: Weighted undirected graph representing items and co-occurrences
- **Graph Traversal**: BFS algorithm to find related items within specified depth
- **Top-K Queries**: Identify most common item combinations using merge sort
- **Recommendation**: Query top items frequently bought together based on co-occurrence frequency
- **Visualization**: Graph visualization using matplotlib and networkx

## Installation

### Requirements

- Python 3.7+
- pip

### Setup

1. **Clone or download the project**

```bash
cd supermarket-basket-graph
```

2. **Create virtual environment (recommended)**

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

Dependencies:
- `matplotlib>=3.5.0` - Graph visualization
- `networkx>=2.6.0` - Network graph plotting


## Usage

### Run Main Program

```bash
cd src
python main.py
```

The program will:
1. Load data from `data/Supermarket_dataset_PAI.csv`
2. Build a weighted graph from transactions
3. Display statistics
4. Optionally generate graph visualization
5. Start interactive query menu

### Query Functions

Interactive menu supports:
1. Query items most frequently purchased with a given item
2. Query Top-K most frequent item pairs
3. Query if two items are frequently purchased together
4. BFS Query: Find related items within specified depth
5. Display graph statistics
6. Exit


## Running Tests

Run all tests:

```bash
python -m unittest discover -s tests -v
```


### Test Coverage

- `test_graph.py`: Graph data structure operations
- `test_loader.py`: CSV loading and transaction grouping
- `test_algorithms.py`: Algorithms (BFS, merge sort, Top-K, recommendations)
- `test_integration.py`: End-to-end integration tests with actual dataset

**Note**: Integration tests require the module-provided data file `data/Supermarket_dataset_PAI.csv`, which is not redistributed in this repository.

## Project Structure

```
supermarket-basket-graph/
├── README.md
├── requirements.txt
├── data/
│   └── Supermarket_dataset_PAI.csv
├── src/
│   ├── main.py              # Main entry point
│   ├── graph.py             # Graph data structure (ItemGraph)
│   ├── loader.py            # CSV data loading
│   ├── algorithms.py        # Graph algorithms (BFS, merge sort, Top-K, recommendations)
│   ├── query_engine.py      # Interactive query interface
│   └── visualizer.py        # Graph visualization
└── tests/
    ├── test_graph.py
    ├── test_loader.py
    ├── test_algorithms.py
    └── test_integration.py
```



## Troubleshooting

- **CSV file not found**: Ensure `data/Supermarket_dataset_PAI.csv` exists
- **Import errors**: Run from `src` directory or add `src` to Python path
- **Visualization not displaying**: Check matplotlib installation
- **Test failures**: Verify data file exists and Python version is 3.7+


## Author

Faye (Yifei) Niu
