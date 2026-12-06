"""Weather forecast API client using the Open-Meteo Forecast API."""

from __future__ import annotations

from typing import Any, Optional

import requests

from weather_cli.exceptions import MalformedAPIResponseError, WeatherAPIError

FORECAST_API_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_TIMEOUT_SECONDS = 10.0
DAILY_FIELDS = (
    "weather_code,"
    "temperature_2m_min,"
    "temperature_2m_max,"
    "precipitation_probability_max,"
    "wind_speed_10m_max"
)
VALID_UNITS = ("celsius", "fahrenheit")


def fetch_daily_forecast(
    latitude: float,
    longitude: float,
    units: str = "celsius",
    days: int = 5,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    session: Optional[requests.Session] = None,
) -> dict[str, Any]:
    """Fetch daily weather forecast data from the Open-Meteo Forecast API.

    Args:
        latitude: Geographic latitude in WGS84 decimal degrees.
        longitude: Geographic longitude in WGS84 decimal degrees.
        units: Temperature unit ('celsius' or 'fahrenheit').
        days: Number of forecast days to request (1 to 16).
        timeout: HTTP request timeout in seconds.
        session: Optional requests.Session instance for connection reuse or testing.

    Returns:
        Parsed JSON dictionary from the Open-Meteo Forecast API.

    Raises:
        ValueError: If units or days are outside valid ranges.
        WeatherAPIError: If a network, timeout, rate-limit, or HTTP error occurs.
        MalformedAPIResponseError: If the API returns invalid JSON or unexpected structure.
    """
    normalized_units = units.strip().lower()
    if normalized_units not in VALID_UNITS:
        raise ValueError(
            f"Unsupported temperature unit '{units}'. Choose 'celsius' or 'fahrenheit'."
        )
    if not 1 <= days <= 16:
        raise ValueError("Forecast days must be between 1 and 16.")

    http_client = session or requests
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": DAILY_FIELDS,
        "temperature_unit": normalized_units,
        "forecast_days": days,
        "timezone": "auto",
    }

    try:
        response = http_client.get(FORECAST_API_URL, params=params, timeout=timeout)
    except requests.exceptions.Timeout as exc:
        raise WeatherAPIError(
            f"Weather forecast request timed out after {timeout} seconds."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise WeatherAPIError(
            "Unable to connect to the Open-Meteo forecast service. "
            "Check your internet connection."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise WeatherAPIError(f"Weather forecast request failed: {exc}") from exc

    if response.status_code == 429:
        raise WeatherAPIError(
            "Rate limit exceeded on the forecast service (HTTP 429). "
            "Please wait and try again."
        )
    if response.status_code >= 400:
        raise WeatherAPIError(
            f"Weather forecast service returned HTTP {response.status_code}."
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise MalformedAPIResponseError(
            "Weather forecast service returned invalid JSON."
        ) from exc

    if not isinstance(payload, dict):
        raise MalformedAPIResponseError("Unexpected forecast response format.")

    if payload.get("error"):
        reason = payload.get("reason", "Unknown API error.")
        raise WeatherAPIError(f"Forecast API error: {reason}")

    return payload
