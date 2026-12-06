# Weather Forecast CLI (Assignment 10)

A beginner-friendly, modular Python command-line application that fetches a live 5-day weather forecast for any city using the public [Open-Meteo](https://open-meteo.com/) Geocoding and Forecast APIs.

## Features

- Resolves city names (including multi-word names such as `"New York"`) to latitude/longitude coordinates via the Open-Meteo Geocoding API.
- Fetches a 5-day daily forecast (configurable from 1 to 16 days) via the Open-Meteo Forecast API — **no API key required**.
- Supports both **Celsius (`°C`)** and **Fahrenheit (`°F`)** temperature units.
- Maps official WMO weather codes to human-readable descriptions (e.g., `Clear sky`, `Light drizzle`, `Moderate rain`).
- Displays date, condition, minimum temperature, maximum temperature, precipitation probability, and maximum wind speed in an aligned terminal table.
- Gracefully handles invalid cities, invalid CLI arguments, timeouts, connection failures, HTTP 429 rate limits, and malformed JSON responses.
- Includes 21 deterministic, fully mocked unit tests using `pytest`.

## Project Structure

```text
Assignment_10/
├── weather_cli/
│   ├── __init__.py
│   ├── cli.py           # argparse CLI definition and argument validation
│   ├── exceptions.py    # Custom exception hierarchy
│   ├── forecast.py      # WMO code mapping, response parsing, table formatting
│   ├── geocoding.py     # Open-Meteo Geocoding API client
│   ├── main.py          # Application orchestration and exit codes
│   └── weather_api.py   # Open-Meteo Forecast API client
├── tests/
│   ├── __init__.py
│   ├── test_forecast.py
│   ├── test_geocoding.py
│   └── test_weather_api.py
├── documentation/
│   ├── AI_Prompts_and_Responses.md
│   ├── Assignment_10_Report.md
│   ├── Production_Handoff_Checklist.md
│   └── commands_executed.md
├── screenshots/
├── main.py              # Root entry point delegating to weather_cli.main
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10+ (tested on Python 3.14.6)
- Internet access for live forecast queries (not required for unit tests)

## Installation & Virtual Environment Setup

```bash
cd Assignment_10
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Usage

Show CLI help:

```bash
python main.py --help
```

Fetch a 5-day forecast in Celsius (default):

```bash
python main.py --city Mumbai --units celsius
```

Fetch a 5-day forecast in Fahrenheit:

```bash
python main.py --city London --units fahrenheit
```

Fetch a forecast for a city containing spaces:

```bash
python main.py --city "New York" --units celsius
```

Optional `--days` flag (1 to 16, default 5):

```bash
python main.py --city Tokyo --units celsius --days 5
```

## Running Unit Tests

All unit tests mock external HTTP calls and run completely offline:

```bash
python -m pytest -v
```

## Error Handling Notes

| Scenario | Behavior | Exit Code |
| :--- | :--- | :---: |
| Unknown / misspelled city | Prints clear `Error: No matching city found...` message to `stderr` | `1` |
| Network / timeout / HTTP error | Prints clear `Error: ...` message describing the failure | `1` |
| Invalid `--units` value | `argparse` prints valid choices (`celsius, fahrenheit`) | `2` |
| Missing `--city` flag | `argparse` reports required argument `--city/-c` | `2` |
