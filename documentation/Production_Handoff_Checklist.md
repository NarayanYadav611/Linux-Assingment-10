# Production Handoff Checklist — Weather Forecast CLI

This checklist documents what must be verified before handing the Weather Forecast CLI application to another developer or preparing it for a production deployment.

> **Deployment Disclosure:** This application has been developed, executed, and verified **locally only**. It has **not** been deployed to a production server, container registry, or package repository. Production deployment items are accurately marked as **Pending**.

Status legend:
- **Completed** — Verified in this workspace.
- **Not applicable** — Does not apply to the current Open-Meteo public CLI architecture.
- **Pending** — Required before actual production release or team handoff.

---

## 1. Environment Variables

| Item | Status | Notes |
| :--- | :--- | :--- |
| Document required/optional environment variables | **Completed** | Optional `WEATHER_API_TIMEOUT` (default `10` seconds) is supported in `weather_cli/main.py` and documented in `.env.example`. |
| Provide `.env.example` template | **Completed** | Created `.env.example` with non-sensitive defaults and a commented placeholder (`WEATHER_API_KEY`) for future keyed providers. |
| Exclude `.env` from version control via `.gitignore` | **Completed** | `.env` and `.env.local` are listed in `.gitignore`. |
| Store live API credentials in a secret manager | **Not applicable** | Open-Meteo public Geocoding and Forecast endpoints require no API key. If migrating to a paid/keyed provider (e.g., OpenWeatherMap or WeatherAPI), load the key strictly from `os.getenv("WEATHER_API_KEY")` or a cloud secret manager—never hardcode it in source code. |

---

## 2. Dependencies

| Item | Status | Notes |
| :--- | :--- | :--- |
| Specify supported Python version | **Completed** | Documented in `README.md` (Python 3.10+, verified on Python 3.14.6). |
| Minimize third-party packages | **Completed** | Only `requests` (runtime) and `pytest` (testing) are required. |
| Pin exact dependency versions in `requirements.txt` | **Completed** | `requests==2.34.2` and `pytest==9.2.0` pinned in `requirements.txt`. |
| Separate runtime and dev dependencies if packaging | **Pending** | Consider splitting `requirements-dev.txt` or `pyproject.toml` optional dependencies before publishing to PyPI or CI. |

---

## 3. Installation

| Item | Status | Notes |
| :--- | :--- | :--- |
| Virtual environment creation instructions | **Completed** | Documented in `README.md` (`python3 -m venv .venv`). |
| Reproducible dependency installation | **Completed** | Verified with `pip install -r requirements.txt` inside `.venv`. |
| Installable console script (`pyproject.toml`) | **Pending** | Optional enhancement if distributing the CLI globally via `pipx` or `pip install .`. |

---

## 4. Configuration

| Item | Status | Notes |
| :--- | :--- | :--- |
| Externalize API URLs as module constants | **Completed** | `GEOCODING_API_URL` and `FORECAST_API_URL` are defined as named constants. |
| Configurable HTTP timeouts | **Completed** | Defaults to `10.0` seconds and can be overridden via `WEATHER_API_TIMEOUT`. |
| Sensible CLI defaults (`--units celsius`, `--days 5`) | **Completed** | Implemented and validated in `weather_cli/cli.py`. |

---

## 5. Deployment

| Item | Status | Notes |
| :--- | :--- | :--- |
| Single clean application entry point | **Completed** | Root `main.py` delegates directly to `weather_cli.main:main`. |
| Document standard execution commands | **Completed** | Documented in `README.md` and `--help` output. |
| Verify outbound HTTPS connectivity to Open-Meteo | **Completed** | Verified locally against `geocoding-api.open-meteo.com` and `api.open-meteo.com`. |
| Provision target runtime environment / container | **Pending** | Not yet deployed; local execution only. |
| Configure CI/CD pipeline to run `pytest` on push | **Pending** | Recommended (e.g., GitHub Actions) before team production handoff. |

---

## 6. Error Handling

| Item | Status | Notes |
| :--- | :--- | :--- |
| Custom domain exception hierarchy | **Completed** | `WeatherCLIError`, `CityNotFoundError`, `WeatherAPIError`, `MalformedAPIResponseError`. |
| Handle network timeouts and connection errors | **Completed** | Caught via `requests.exceptions.Timeout` / `ConnectionError` / `RequestException`. |
| Handle HTTP 429 rate limits and 4xx/5xx responses | **Completed** | Explicitly checked before parsing JSON. |
| Validate malformed JSON and missing daily fields | **Completed** | Validated in `geocoding.py`, `weather_api.py`, and `forecast.py`. |
| Return non-zero exit codes on errors | **Completed** | Returns `1` for runtime/API errors and `2` for CLI validation errors. |

---

## 7. Logging

| Item | Status | Notes |
| :--- | :--- | :--- |
| Separate user-facing stdout from error stderr | **Completed** | Forecast tables print to `stdout`; errors print to `stderr`. |
| Structured file/JSON logging with `--verbose` flag | **Pending** | Recommended if the CLI is scheduled via cron or integrated into automated pipelines. |

---

## 8. Testing

| Item | Status | Notes |
| :--- | :--- | :--- |
| Automated unit test suite with `pytest` | **Completed** | 21 unit tests across `test_geocoding.py`, `test_weather_api.py`, and `test_forecast.py`. |
| Mock all external HTTP requests in unit tests | **Completed** | Uses `unittest.mock.MagicMock` for `requests.Session`; zero network calls during `pytest`. |
| Cover error handling and CLI validation | **Completed** | Covers invalid city, invalid units, missing city, HTTP 429/500, timeouts, and malformed JSON. |
| Verify all unit tests pass locally | **Completed** | `21 passed in 0.36s`. |

---

## 9. Documentation

| Item | Status | Notes |
| :--- | :--- | :--- |
| `README.md` with setup, usage, and examples | **Completed** | Covers setup, Celsius/Fahrenheit examples, tests, and exit codes. |
| API endpoints and WMO code mapping documented | **Completed** | Documented in source code and `Assignment_10_Report.md`. |
| Known limitations and troubleshooting documented | **Completed** | Covered in `Assignment_10_Report.md` and `README.md`. |

---

## 10. Security and Maintenance

| Item | Status | Notes |
| :--- | :--- | :--- |
| No hardcoded API keys or secrets in codebase | **Completed** | Verified across all files. |
| HTTPS-only API endpoints | **Completed** | Both Open-Meteo endpoints use `https://`. |
| Input validation on CLI arguments | **Completed** | Rejects empty city strings, invalid units, and out-of-range `--days`. |
| Periodic dependency vulnerability scanning | **Pending** | Run `pip-audit` or Dependabot checks on a recurring schedule in production. |
| Monitor Open-Meteo API terms and rate limits | **Pending** | Open-Meteo free tier is for non-commercial use; a commercial license is needed for commercial production workloads. |
