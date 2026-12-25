# Public-Health Data Tool

A command-line tool, written test-first, for loading, cleaning, filtering, summarising and visualising public-health CSV data. It is demonstrated on Our World in Data's COVID-19 dataset.

## Setup

```bash
pip install -r requirements.txt
mkdir -p data/raw
# download owid-covid-data.csv from https://github.com/owid/covid-19-data/tree/master/public/data into data/raw/
python src/main.py        # interactive menu, or choose demo mode
python -m pytest -q       # unit tests
```

## Modules (`src/`)

| Module | Responsibility |
|---|---|
| `data_loader.py` | Load CSV / SQLite into pandas, validate files |
| `data_cleaner.py` | Missing values, type conversion, country-name normalisation |
| `data_filter.py` | Location, date-range and indicator filters, combinable |
| `data_summary.py` | Summary statistics, grouped summaries, trend direction |
| `visualisation.py` | Line, bar, trend and comparison charts (PNG) |
| `database.py` | SQLite storage with full CRUD and filtered queries |
| `exporter.py` | Export filtered/summarised data to CSV |
| `logger.py` | Timestamped user-action log |
| `cli.py`, `main.py` | Interactive menu and demo workflow |

Design diagrams are in [`diagrams/`](diagrams). Data © Our World in Data, CC BY 4.0.
