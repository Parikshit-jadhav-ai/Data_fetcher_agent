# Data Fetcher Agent

A lightweight Python agent that pulls data from multiple source types (CSV, JSON, SQLite), applies configurable field mappings, and produces structured regulatory-style reports — all driven by a single YAML config file.

## Project Structure

```
data_fetcher_agent/
├── config/
│   └── regulatory_mappings.yaml   # report definitions and source connections
├── mock_data/
│   ├── core_banking_accounts.csv  # sample accounts data
│   ├── transactions.json          # sample transactions
│   └── seed_customers_db.py       # creates the SQLite customers DB
├── src/
│   ├── agent.py                   # orchestrates report runs
│   ├── mapper.py                  # field filtering and aggregation
│   ├── logger.py                  # rotating file + console logger
│   ├── exceptions.py              # custom exception hierarchy
│   └── connectors/
│       ├── base.py                # retry logic shared by all connectors
│       ├── csv_connector.py
│       ├── json_connector.py
│       └── sqlite_connector.py
├── tests/                         # pytest test suite (19 tests)
├── run.py                         # CLI entry point
└── requirements.txt
```

## Quick Start

```bash
pip install -r requirements.txt

# Run all reports
python run.py

# Run a single report
python run.py rbi_kyc_risk_summary
```

Output JSON files land in `output/`. Logs go to `logs/fetcher.log`.

## Adding a New Report

Open `config/regulatory_mappings.yaml` and add a block under `reports:`:

```yaml
reports:
  my_new_report:
    description: "Short description"
    sources:
      - core_banking_accounts
    metrics:
      total_balance:
        source: core_banking_accounts
        field: balance
        filter: { status: ACTIVE }
        aggregate: sum   # sum | count | avg | min | max
```

No code changes needed for simple field renames or new aggregations.

## Adding a New Data Source

1. Add a connector entry under `sources:` in the YAML:
   ```yaml
   sources:
     my_source:
       type: csv          # csv | json | sqlite
       path: mock_data/my_file.csv
   ```
2. Reference it in any report metric via `source: my_source`.

## Running Tests

```bash
pytest tests/ -v
```

## Environment Variables

| Variable | Default | Effect |
|---|---|---|
| `FETCHER_FAIL_RATE` | `0.0` | Float 0–1. Fraction of fetch attempts that fail, to simulate flaky sources. |
