# Stock Portfolio Performance Tracker

A small CLI tool written in Python 3 to track stock holdings, calculate profit/loss against current prices, and export the snapshot to CSV. Built using only the standard library for Datheon Python Programming Task 2.

## Files

- `portfolio.py` — Interactive CLI, input validation, price resolution, P&L calculation, and CSV writer.
- `constituents.csv` — S&P 500 reference data (symbol, company name, sector, exchange).
- `prices.csv` — Local sample prices for offline runs.
- `portfolio_summary.csv` — Generated output file created after each run.

## Requirements

- Python 3.9+ (no external packages needed)

## Usage

```bash
cd task-02-portfolio-tracker
python portfolio.py