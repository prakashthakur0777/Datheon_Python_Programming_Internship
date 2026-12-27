# Weather Forecast CLI (Open-Meteo)

Python 3 standard library CLI that queries the Open-Meteo Forecast API, maps WMO weather codes, prints current and daily summaries, and exports hourly data to CSV.

## Files
- `weather.py` — API client, WMO code lookup, terminal report, and CSV writer
- `README.md` — usage instructions

## How to Run
```bash
python weather.py --city Jaipur --lat 26.9124 --lon 75.7873 --days 7