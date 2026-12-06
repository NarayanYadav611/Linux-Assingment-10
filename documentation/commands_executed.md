# Commands Executed Log

This document records the actual commands executed during development, testing, and verification of Assignment 10.

---

## 1. Workspace Inspection & API Verification

```bash
ls -la && python3 --version && which pytest || true
```
- Observed Python version: `Python 3.14.6`

```bash
curl -sS --max-time 10 "https://geocoding-api.open-meteo.com/v1/search?name=Mumbai&count=1&language=en&format=json" | head -c 500
curl -sS --max-time 10 "https://api.open-meteo.com/v1/forecast?latitude=19.07283&longitude=72.88261&daily=weather_code,temperature_2m_min,temperature_2m_max,precipitation_probability_max&temperature_unit=fahrenheit&forecast_days=5&timezone=auto" | head -c 600
```
- Verified live HTTP 200 JSON responses from both Open-Meteo endpoints.

---

## 2. Project Setup & Virtual Environment

```bash
mkdir -p Assignment_10/weather_cli Assignment_10/tests Assignment_10/documentation Assignment_10/screenshots
cd Assignment_10
python3 -m venv .venv
```

---

## 3. Dependency Installation

```bash
.venv/bin/pip install --upgrade pip
.venv/bin/pip install requests pytest
.venv/bin/pip freeze | grep -iE '^(requests|pytest)=='
```
- Installed and pinned:
  - `requests==2.34.2`
  - `pytest==9.2.0`

---

## 4. Unit Testing

```bash
cd Assignment_10
.venv/bin/python -m pytest -v
```
- Result: `21 passed in 0.36s` (all external API calls mocked).

---

## 5. Application Execution & Live API Verification

```bash
cd Assignment_10
.venv/bin/python main.py --help
.venv/bin/python main.py --city Mumbai --units celsius
.venv/bin/python main.py --city London --units fahrenheit
.venv/bin/python main.py --city "New York" --units celsius
```
- Verified live 5-day forecasts (`2026-12-06` to `2026-12-10`) for Mumbai (°C), London (°F), and New York (°C, city name containing a space).

---

## 6. Error-Handling Verification

```bash
cd Assignment_10
.venv/bin/python main.py --city InvalidCityXYZ999 --units celsius
.venv/bin/python main.py --city Mumbai --units kelvin
.venv/bin/python main.py --units celsius
```
- Verified exit code `1` with friendly error message for invalid city.
- Verified exit code `2` with `argparse` validation error for invalid `--units` (`kelvin`) and missing required `--city`.

---

## 7. Final Validation & Screenshot Capture

- Verified all project files, ran final `pytest -v`, and captured genuine terminal/file screenshots into `Assignment_10/screenshots/`.
