"""Geocoding module using the Open-Meteo Geocoding API."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import requests

from weather_cli.exceptions import (
    CityNotFoundError,
    MalformedAPIResponseError,
    WeatherAPIError,
)

GEOCODING_API_URL = "https://geocoding-api.open-meteo.com/v1/search"
DEFAULT_TIMEOUT_SECONDS = 10.0


@dataclass(frozen=True)
class Location:
    """Geographic location resolved for a city query."""

    name: str
    latitude: float
    longitude: float
    country: str = ""
    admin1: str = ""
    timezone: str = "auto"

    @property
    def display_name(self) -> str:
        """Return a human-readable location label such as 'Mumbai, Maharashtra, India'."""
        parts = [self.name]
        if self.admin1 and self.admin1.lower() != self.name.lower():
            parts.append(self.admin1)
        if self.country:
            parts.append(self.country)
        return ", ".join(parts)


def geocode_city(
    city: str,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    session: Optional[requests.Session] = None,
) -> Location:
    """Resolve a city name to coordinates using the Open-Meteo Geocoding API.

    Args:
        city: City name to search for.
        timeout: HTTP request timeout in seconds.
        session: Optional requests.Session instance for connection reuse or testing.

    Returns:
        A Location dataclass containing coordinates and metadata.

    Raises:
        CityNotFoundError: If the city is empty or no matching location is found.
        WeatherAPIError: If a network, timeout, rate-limit, or HTTP error occurs.
        MalformedAPIResponseError: If the response JSON is invalid or missing fields.
    """
    cleaned_city = city.strip()
    if not cleaned_city:
        raise CityNotFoundError("City name cannot be empty.")

    http_client = session or requests
    params = {
        "name": cleaned_city,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    try:
        response = http_client.get(GEOCODING_API_URL, params=params, timeout=timeout)
    except requests.exceptions.Timeout as exc:
        raise WeatherAPIError(
            f"Geocoding request timed out after {timeout} seconds."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        raise WeatherAPIError(
            "Unable to connect to the Open-Meteo geocoding service. "
            "Check your internet connection."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise WeatherAPIError(f"Geocoding request failed: {exc}") from exc

    if response.status_code == 429:
        raise WeatherAPIError(
            "Rate limit exceeded on the geocoding service (HTTP 429). "
            "Please wait and try again."
        )
    if response.status_code >= 400:
        raise WeatherAPIError(
            f"Geocoding service returned HTTP {response.status_code}."
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise MalformedAPIResponseError(
            "Geocoding service returned invalid JSON."
        ) from exc

    if not isinstance(payload, dict):
        raise MalformedAPIResponseError("Unexpected geocoding response format.")

    if payload.get("error"):
        reason = payload.get("reason", "Unknown API error.")
        raise WeatherAPIError(f"Geocoding API error: {reason}")

    results = payload.get("results")
    if not results or not isinstance(results, list):
        raise CityNotFoundError(
            f"No matching city found for '{cleaned_city}'. "
            "Please check the spelling and try again."
        )

    match = results[0]
    if not isinstance(match, dict):
        raise MalformedAPIResponseError("Invalid location entry in geocoding response.")

    try:
        latitude = float(match["latitude"])
        longitude = float(match["longitude"])
        name = str(match["name"])
    except (KeyError, TypeError, ValueError) as exc:
        raise MalformedAPIResponseError(
            "Geocoding response is missing required coordinate fields."
        ) from exc

    return Location(
        name=name,
        latitude=latitude,
        longitude=longitude,
        country=str(match.get("country") or ""),
        admin1=str(match.get("admin1") or ""),
        timezone=str(match.get("timezone") or "auto"),
    )
