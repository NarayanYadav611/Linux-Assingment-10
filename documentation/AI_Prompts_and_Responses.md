# AI-Assisted Development Log — Prompts and Responses

This document records the actual AI-assisted engineering workflow used to build, refactor, harden, and test the Weather Forecast CLI application for Assignment 10.

---

## Stage 1 — Initial Code Generation & API Verification

### Prompt / Task Instruction
> Build a working Python command-line application that fetches a 5-day weather forecast from the public Open-Meteo API (using its Geocoding API to convert a city name to coordinates, then its Forecast API to retrieve daily forecast data). Accept `--city` (required) and `--units` (`celsius` or `fahrenheit`) using `argparse`, verify Open-Meteo's current official endpoint structure and WMO weather codes before coding, and do not hardcode or fabricate weather results.

### AI Response Summary
1. Verified Open-Meteo's current official endpoints and parameters:
   - **Geocoding API:** `GET https://geocoding-api.open-meteo.com/v1/search?name=<city>&count=1&language=en&format=json`
   - **Forecast API:** `GET https://api.open-meteo.com/v1/forecast?latitude=<lat>&longitude=<lon>&daily=weather_code,temperature_2m_min,temperature_2m_max,precipitation_probability_max,wind_speed_10m_max&temperature_unit=<celsius|fahrenheit>&forecast_days=5&timezone=auto`
2. Verified live connectivity using `curl` against both endpoints for Mumbai, confirming `temperature_unit=fahrenheit` and `forecast_days=5` return valid daily JSON arrays.
3. Set up an isolated Python 3.14.6 virtual environment (`.venv`) and installed only minimal dependencies (`requests==2.34.2` and `pytest==9.2.0`).

### Initial Conceptual Workflow Generated
- Step 1: Parse `--city` and `--units` with `argparse`.
- Step 2: Query Open-Meteo Geocoding API for the top matching city coordinates.
- Step 3: Query Open-Meteo Forecast API with `latitude`, `longitude`, `daily` variables, `temperature_unit`, `forecast_days=5`, and `timezone=auto`.
- Step 4: Map WMO numeric weather codes to readable strings and print a formatted 5-day table.

### Verification Result
Live `curl` checks returned HTTP 200 with 5 days of real forecast data (`2026-12-06` through `2026-12-10`) for Mumbai without requiring an API key.

---

## Stage 2 — Refactoring into Modular Architecture

### Prompt / Task Instruction
> Refactor the weather CLI design into clean, maintainable, beginner-friendly Python modules separating CLI argument parsing, city geocoding, weather API requests, forecast processing, terminal presentation, and error handling. Include docstrings, type hints, and a single root `main.py` entry point.

### AI Response Summary
Rather than keeping all logic in a single monolithic script, the codebase was structured into dedicated single-responsibility modules under `weather_cli/`:

| Module | Responsibility |
| :--- | :--- |
| `weather_cli/cli.py` | `argparse` configuration, custom validators (`_validate_city`, `_validate_units`, `_validate_days`), and `--help` examples. |
| `weather_cli/geocoding.py` | `Location` dataclass and `geocode_city()` client for the Open-Meteo Geocoding API. |
| `weather_cli/weather_api.py` | `fetch_daily_forecast()` client for the Open-Meteo Forecast API. |
| `weather_cli/forecast.py` | `WMO_WEATHER_CODES` dictionary, `DailyForecast` dataclass, `parse_daily_forecast()` (data layer), and `format_forecast_table()` (presentation layer). |
| `weather_cli/exceptions.py` | Custom exception hierarchy (`WeatherCLIError`, `CityNotFoundError`, `WeatherAPIError`, `MalformedAPIResponseError`). |
| `weather_cli/main.py` | Application orchestration (`run_cli`, `main`) and environment timeout lookup. |
| `main.py` | Thin root-level entry point invoking `weather_cli.main.main()`. |

### Key Design Improvements Made
- Added dependency injection (`session: Optional[requests.Session] = None`) to `geocode_city()` and `fetch_daily_forecast()` so unit tests can mock HTTP calls cleanly without patching global state.
- Separated `parse_daily_forecast()` from `format_forecast_table()` so API data validation and terminal rendering can be tested independently.
- Added Python type hints (`from __future__ import annotations`, `dataclass`, `Optional`, `Sequence`) and Google-style docstrings throughout.

---

## Stage 3 — Error Handling & Resilience

### Prompt / Task Instruction
> Add comprehensive error handling for network failures, request timeouts, HTTP status codes (including 429 rate limits), invalid city names, invalid CLI units, and missing or malformed API data. Report accurately if fewer than 5 forecast days are returned rather than fabricating missing days.

### AI Response Summary
Implemented layered error handling across all boundaries:
1. **CLI Validation (`cli.py`):** Rejects empty/whitespace-only city names, invalid `--units` values (case-insensitive check against `celsius`/`fahrenheit`), missing `--city`, and out-of-range `--days` with exit code `2`.
2. **Network & HTTP Errors (`geocoding.py`, `weather_api.py`):** Uses explicit `timeout=10.0` (configurable via `WEATHER_API_TIMEOUT`), catches `Timeout`, `ConnectionError`, and `RequestException`, handles HTTP `429` rate limits and `>= 400` status codes, and checks Open-Meteo's JSON `"error": true` flag.
3. **Data Integrity (`geocoding.py`, `forecast.py`):** Catches invalid JSON (`ValueError`), missing `results` (`CityNotFoundError`), missing coordinate keys, missing `daily` section, empty forecast arrays, and mismatched array lengths (`MalformedAPIResponseError`).
4. **Partial Forecast Accuracy (`forecast.py`):** If the API returns fewer days than requested, `format_forecast_table()` displays only the returned days and appends an explicit note stating how many days were returned.

### Verification Result
Executed live CLI error tests:
- `python main.py --city InvalidCityXYZ999 --units celsius` → Printed `Error: No matching city found for 'InvalidCityXYZ999'. Please check the spelling and try again.` (exit code `1`).
- `python main.py --city Mumbai --units kelvin` → Printed `weather-cli: error: argument --units/-u: Invalid units 'kelvin'. Choose from: celsius, fahrenheit.` (exit code `2`).
- `python main.py --units celsius` → Printed `weather-cli: error: the following arguments are required: --city/-c` (exit code `2`).

---

## Stage 4 — Automated Unit Testing with `pytest`

### Prompt / Task Instruction
> Write deterministic, offline unit tests using `pytest` covering successful city geocoding, successful forecast retrieval and processing, Celsius and Fahrenheit support, invalid city/units handling, network/API failures, malformed responses, and CLI argument validation. Mock all external API requests and run `pytest -v`.

### AI Response Summary
Created three test modules totaling **21 unit tests** using `unittest.mock.MagicMock`:
- `tests/test_geocoding.py` (6 tests): valid city, city with spaces, city not found, timeout, HTTP 429 rate limit, malformed JSON.
- `tests/test_weather_api.py` (7 tests): Celsius query params, Fahrenheit query params, invalid units, connection error, HTTP 500, API `error=True` payload, invalid JSON.
- `tests/test_forecast.py` (8 tests): 5-day parsing + WMO code mapping, missing `daily` section, mismatched array lengths, Celsius formatting + partial days note, Fahrenheit formatting, unknown WMO codes, CLI valid/default args, CLI invalid units/missing city.

### Actual `pytest` Execution Result
```text
============================= test session starts ==============================
platform darwin -- Python 3.14.6, pytest-9.2.0, pluggy-1.7.0
collected 21 items

tests/test_forecast.py::test_parse_daily_forecast_five_days PASSED       [  4%]
tests/test_forecast.py::test_parse_daily_forecast_missing_daily_section PASSED [  9%]
tests/test_forecast.py::test_parse_daily_forecast_mismatched_lengths PASSED [ 14%]
tests/test_forecast.py::test_format_forecast_table_celsius_and_partial_days PASSED [ 19%]
tests/test_forecast.py::test_format_forecast_table_fahrenheit PASSED     [ 23%]
tests/test_forecast.py::test_describe_weather_code_unknown PASSED        [ 28%]
tests/test_forecast.py::test_cli_parse_args_valid_and_defaults PASSED    [ 33%]
tests/test_forecast.py::test_cli_parse_args_invalid_units_and_missing_city PASSED [ 38%]
tests/test_geocoding.py::test_geocode_city_success PASSED                [ 42%]
tests/test_geocoding.py::test_geocode_city_with_spaces PASSED            [ 47%]
tests/test_geocoding.py::test_geocode_city_not_found PASSED              [ 52%]
tests/test_geocoding.py::test_geocode_city_timeout_error PASSED          [ 57%]
tests/test_geocoding.py::test_geocode_city_rate_limit_429 PASSED         [ 61%]
tests/test_geocoding.py::test_geocode_city_malformed_json PASSED         [ 66%]
tests/test_weather_api.py::test_fetch_daily_forecast_celsius_success PASSED [ 71%]
tests/test_weather_api.py::test_fetch_daily_forecast_fahrenheit_success PASSED [ 76%]
tests/test_weather_api.py::test_fetch_daily_forecast_invalid_units PASSED [ 80%]
tests/test_weather_api.py::test_fetch_daily_forecast_connection_error PASSED [ 85%]
tests/test_weather_api.py::test_fetch_daily_forecast_http_500_error PASSED [ 90%]
tests/test_weather_api.py::test_fetch_daily_forecast_api_error_flag PASSED [ 95%]
tests/test_weather_api.py::test_fetch_daily_forecast_invalid_json PASSED [100%]

============================== 21 passed in 0.36s ==============================
```
