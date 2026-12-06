# Assignment 10 Report: AI-Assisted CLI Weather Forecast Tool

## 1. Assignment Title and Objective

**Title:** Assignment 10 — AI-Assisted CLI Weather Forecast Tool

**Objective:** Design, implement, refactor, test, and document a modular Python command-line application that retrieves live 5-day weather forecasts from a public weather API. The assignment demonstrates AI-assisted code generation, clean modular architecture, robust error handling, automated unit testing with mocked HTTP responses, and production handoff preparation.

---

## 2. Introduction

Command-line interface (CLI) tools remain essential in software engineering and DevOps workflows because they are lightweight, scriptable, and easy to automate. Integrating a CLI tool with public REST APIs introduces real-world engineering challenges: converting user-friendly inputs (such as city names) into API parameters (coordinates), validating command-line flags, handling unreliable network conditions, mapping numeric weather codes into readable text, and testing external integrations deterministically without depending on live internet connectivity.

In this assignment, an AI-assisted workflow was used to build a beginner-friendly, maintainable Python weather forecast CLI backed by the public Open-Meteo API.

---

## 3. Tools and Technologies Used

| Category | Tool / Technology | Version / Details |
| :--- | :--- | :--- |
| Programming Language | Python | 3.14.6 |
| CLI Argument Parsing | `argparse` | Python Standard Library |
| HTTP Client | `requests` | `2.34.2` |
| Unit Testing Framework | `pytest` | `9.2.0` |
| Mocking Library | `unittest.mock` | Python Standard Library |
| Weather & Geocoding API | Open-Meteo | Public REST API (JSON, HTTPS) |
| Environment Isolation | `venv` | `.venv/` local virtual environment |

---

## 4. API Selection and Justification

**Selected API:** [Open-Meteo](https://open-meteo.com/)

**Justification:**
1. **No API Key Required:** Open-Meteo provides free, public access to both its Geocoding API and Weather Forecast API without requiring account registration or exposing API keys.
2. **Official Daily Forecast Support:** Supports `forecast_days=5`, automatic local timezone detection (`timezone=auto`), and native unit selection (`temperature_unit=celsius` or `fahrenheit`).
3. **Standardized Weather Codes:** Uses official World Meteorological Organization (WMO) weather interpretation codes (`weather_code`), which map cleanly to human-readable conditions.
4. **High Reliability & Speed:** Returns compact, well-structured JSON responses over HTTPS with sub-second latency.

**Endpoints Used:**
- **Geocoding:** `https://geocoding-api.open-meteo.com/v1/search`
- **Forecast:** `https://api.open-meteo.com/v1/forecast`

---

## 5. Application Architecture

The application follows a layered, modular package design under `weather_cli/` with a single root entry point (`main.py`):

```text
main.py  ──▶  weather_cli/main.py  (Orchestration & exit codes)
                 ├── weather_cli/cli.py          (CLI parsing & validation)
                 ├── weather_cli/geocoding.py    (City → Coordinates)
                 ├── weather_cli/weather_api.py  (Coordinates → Raw daily JSON)
                 ├── weather_cli/forecast.py     (JSON parsing + Table formatting)
                 └── weather_cli/exceptions.py   (Custom error hierarchy)
```

Each module has a single responsibility, making the code easy to read, explain in a viva, and test in isolation.

---

## 6. CLI Argument Implementation

CLI parsing is implemented in `weather_cli/cli.py` using Python's built-in `argparse`:

- `--city` / `-c` (**required**): Accepts any city name, including multi-word names enclosed in quotes (e.g., `"New York"`). Strips whitespace and rejects empty strings.
- `--units` / `-u` (optional, default: `celsius`): Case-insensitive validation allowing only `celsius` or `fahrenheit`. Invalid values (e.g., `kelvin`) are rejected with a clear message and exit code `2`.
- `--days` / `-d` (optional, default: `5`): Validates integer range `1` to `16`.
- `--help` / `-h`: Displays usage instructions, parameter descriptions, and runnable examples.

---

## 7. Five-Day Forecast Implementation

The forecast workflow executes in five steps:
1. **Geocode City:** `geocode_city()` calls the Open-Meteo Geocoding API with `count=1` and returns a `Location` dataclass containing `name`, `latitude`, `longitude`, `country`, `admin1`, and `timezone`.
2. **Fetch Forecast:** `fetch_daily_forecast()` requests `weather_code`, `temperature_2m_min`, `temperature_2m_max`, `precipitation_probability_max`, and `wind_speed_10m_max` for 5 days in the requested unit.
3. **Parse & Validate:** `parse_daily_forecast()` verifies required daily lists and array lengths, maps WMO codes via `describe_weather_code()`, and produces a list of `DailyForecast` objects.
4. **Handle Partial Data Accurately:** If fewer than 5 days are returned, no missing days are invented; instead, an accurate note is appended to the output.
5. **Render Output:** `format_forecast_table()` prints a clean, column-aligned terminal table showing Date, Condition, Min, Max, Rain %, and Max Wind.

---

## 8. Refactoring and Modular Design

During refactoring, monolithic request/print logic was split into cohesive modules:
- **Separation of Concerns:** Network I/O (`geocoding.py`, `weather_api.py`), business/data parsing (`parse_daily_forecast`), and terminal presentation (`format_forecast_table`) are completely decoupled.
- **Testability via Dependency Injection:** API functions accept an optional `session: Optional[requests.Session]` parameter, allowing tests to inject a mock session without making real network calls.
- **Readability & Safety:** Added type hints, frozen `@dataclass` models (`Location`, `DailyForecast`), descriptive names, and docstrings across all modules.

---

## 9. Error-Handling Strategy

A dedicated exception hierarchy in `weather_cli/exceptions.py` enables precise error reporting:
- `CityNotFoundError`: Raised when the geocoding API returns no matching location.
- `WeatherAPIError`: Raised on `requests.exceptions.Timeout`, `ConnectionError`, `RequestException`, HTTP `429` rate limits, HTTP `4xx`/`5xx` status codes, or Open-Meteo JSON `"error": true` responses.
- `MalformedAPIResponseError`: Raised on invalid JSON, missing coordinates, missing `daily` keys, empty day arrays, or mismatched array lengths.

All expected runtime errors are caught in `weather_cli/main.py`, printed cleanly to `stderr` without raw stack traces, and return exit code `1` (or `2` for CLI argument errors).

---

## 10. Unit Testing

Three unit test modules were written using `pytest` and `unittest.mock.MagicMock`:
- `tests/test_geocoding.py` (6 tests): Valid city lookup, city with spaces, unknown city (`CityNotFoundError`), timeout (`WeatherAPIError`), HTTP 429 rate limit, and malformed JSON.
- `tests/test_weather_api.py` (7 tests): Celsius and Fahrenheit parameter forwarding, invalid unit rejection, connection failure, HTTP 500 error, API `error=True` payload, and invalid JSON.
- `tests/test_forecast.py` (8 tests): 5-day parsing and WMO code descriptions, missing `daily` section, mismatched lengths, Celsius formatting with partial-day notice, Fahrenheit formatting, unknown WMO codes, and CLI argument validation.

No test requires internet access; all 21 tests are deterministic and repeatable.

---

## 11. Actual Test Results

### Unit Test Results (`python -m pytest -v`)
- **Total Tests Collected:** 21
- **Passed:** 21
- **Failed:** 0
- **Execution Time:** 0.36 seconds

### Live CLI Verification Results (2026-12-06)
1. **Mumbai (`--units celsius`):** Resolved to `Mumbai, Maharashtra, India (19.0728, 72.8826)`. Displayed 5 days (`2026-12-06` to `2026-12-10`), `Clear sky`, temperatures `22.8°C–33.8°C`.
2. **London (`--units fahrenheit`):** Resolved to `London, England, United Kingdom (51.5085, -0.1257)`. Displayed 5 days (`2026-12-06` to `2026-12-10`), `Overcast` / `Light drizzle`, temperatures `39.2°F–53.9°F`.
3. **New York (`--city "New York" --units celsius`):** Resolved to `New York, United States (40.7143, -74.0060)`. Displayed 5 days with `Moderate rain`, `Clear sky`, and `Overcast`.
4. **Error Cases:** Invalid city (`InvalidCityXYZ999`) exited with code `1`; invalid unit (`kelvin`) and missing `--city` exited with code `2`.

---

## 12. Production Handoff Strategy

A full 10-section checklist was prepared in `documentation/Production_Handoff_Checklist.md`, covering environment variables, pinned dependencies, installation, configuration, deployment considerations, error handling, logging, testing, documentation, and security/maintenance. Although Open-Meteo does not require an API key, `.env.example` and `.gitignore` establish safe patterns for managing credentials if a keyed provider is adopted later. Deployment items remain accurately marked **Pending** because the tool has only been verified locally.

---

## 13. Limitations

1. **Disambiguation:** The geocoding query uses `count=1`, selecting the highest-ranked city match (e.g., `"Springfield"` returns the top-ranked result rather than prompting the user to choose among multiple matches).
2. **Internet Dependency:** Live forecasts require outbound HTTPS access to Open-Meteo; no offline caching is implemented.
3. **Non-Commercial API Tier:** Open-Meteo's free public API is intended for non-commercial use; commercial production deployments require a paid Open-Meteo plan.
4. **Local-Only Verification:** The application has not yet been packaged to PyPI or deployed in a CI/CD pipeline.

---

## 14. Conclusion

Assignment 10 was completed end-to-end. The resulting CLI Weather Forecast Tool integrates live Open-Meteo Geocoding and Forecast APIs, supports both Celsius and Fahrenheit units, handles invalid inputs and network failures gracefully, passes all 21 mocked `pytest` unit tests, and includes thorough academic documentation and a production handoff checklist.
