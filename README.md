# PyFlowLedger — Relational SQLite & Linear Regression Forecaster

A zero-dependency data processing and analytics engine built with Python (`csv`, `json`, `sqlite3`, `statistics`). It cleans raw transaction logs, builds a normalized relational SQLite database, and forecasts future revenue using Ordinary Least Squares (OLS) linear regression.

## Key Features
- **Deduplication & Validation:** Removes duplicate transaction IDs, negative amounts, and incomplete records before database insertion.
- **Relational SQLite Architecture:** Enforces foreign key constraints (`PRAGMA foreign_keys = ON`) between `customers` and `transactions` tables and aggregates segment performance using `INNER JOIN` and `GROUP BY`.
- **Linear Regression From Scratch:** Implements the Ordinary Least Squares formula ($y = mx + b$) using Python's `statistics` module to predict next-day revenue without external ML libraries.
- **JSON Export:** Saves segment breakdowns and regression equations to `ledger_report.json`.

## Project Structure
- `pyflow_ledger.py` — Database builder and regression analysis script
- `transactions.csv` — Sample raw transaction records
- `ledger_report.json` — Sample generated analytics output

## How to Run
```bash
python3 pyflow_ledger.py
```
