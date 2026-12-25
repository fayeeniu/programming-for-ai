# programming-for-ai

Two Python tools from my MSc Programming for AI module, each written test-first with its own pytest suite.

## public-health-data-tool

A command-line tool for loading, cleaning, filtering, summarising and charting public-health CSV data, demonstrated on Our World in Data's COVID-19 dataset. It stores data in SQLite with full create, read, update and delete operations, exports to CSV and logs each user action. It has ten modules and about 170 tests. Design diagrams are in [`diagrams/`](public-health-data-tool/diagrams).

```bash
cd public-health-data-tool
pip install -r requirements.txt
# put owid-covid-data.csv from https://github.com/owid/covid-19-data in data/raw/
python -m pytest -q
python src/main.py
```

## supermarket-basket-graph

Turns 14,963 shopping baskets into a weighted item graph and answers questions like "what is bought with yogurt?". Top-k pairs use merge sort (O(E log E)), and related-item search uses breadth-first search with a depth limit (O(V + E)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/basket_graph-dark.png">
  <img alt="The 30 strongest item pairs. Whole milk is the hub, linked most strongly to other vegetables, rolls/buns, soda and yogurt." src="assets/basket_graph-light.png" width="640">
</picture>

The 30 strongest item pairs. Line thickness shows how many baskets contain the pair.

```bash
cd supermarket-basket-graph
pip install -r requirements.txt
python -m pytest -q --ignore=tests/test_integration.py
cd src && python main.py
```

The transaction dataset came with the module and is not included. The CLI and integration tests expect it at `supermarket-basket-graph/data/Supermarket_dataset_PAI.csv`.

## About

Coursework for Programming for AI, MSc Applied AI, University of Warwick, 2025. COVID-19 data © Our World in Data, CC BY 4.0. MIT licence.
