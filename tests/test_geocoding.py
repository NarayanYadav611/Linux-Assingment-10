"""Unit tests for the geocoding module (mocked HTTP responses)."""

from unittest.mock import MagicMock

import pytest
import requests

from weather_cli.exceptions import (
    CityNotFoundError,
    MalformedAPIResponseError,
    WeatherAPIError,
)
from weather_cli.geocoding import Location, geocode_city


def _make_mock_session(status_code: int = 200, json_data=None, json_error=None):
    """Create a mocked requests.Session returning a configured response."""
    response = MagicMock()
    response.status_code = status_code
    if json_error is not None:
        response.json.side_effect = json_error
    else:
        response.json.return_value = json_data

    session = MagicMock(spec=requests.Session)
    session.get.return_value = response
    return session


def test_geocode_city_success():
    """Valid city returns a populated Location object."""
    mock_payload = {
        "results": [
            {
                "name": "Mumbai",
                "latitude": 19.07283,
                "longitude": 72.88261,
                "country": "India",
                "admin1": "Maharashtra",
                "timezone": "Asia/Kolkata",
            }
        ]
    }
    session = _make_mock_session(status_code=200, json_data=mock_payload)

    location = geocode_city("Mumbai", session=session)

    assert isinstance(location, Location)
    assert location.name == "Mumbai"
    assert location.latitude == pytest.approx(19.07283)
    assert location.longitude == pytest.approx(72.88261)
    assert location.display_name == "Mumbai, Maharashtra, India"
    session.get.assert_called_once()


def test_geocode_city_with_spaces():
    """City names containing spaces are passed cleanly to the API."""
    mock_payload = {
        "results": [
            {
                "name": "New York",
                "latitude": 40.71427,
                "longitude": -74.00597,
                "country": "United States",
                "admin1": "New York",
                "timezone": "America/New_York",
            }
        ]
    }
    session = _make_mock_session(status_code=200, json_data=mock_payload)

    location = geocode_city("  New York  ", session=session)

    assert location.name == "New York"
    assert location.display_name == "New York, United States"
    _, kwargs = session.get.call_args
    assert kwargs["params"]["name"] == "New York"


def test_geocode_city_not_found():
    """Missing or empty results raise CityNotFoundError."""
    session = _make_mock_session(status_code=200, json_data={"generationtime_ms": 0.2})

    with pytest.raises(CityNotFoundError, match="No matching city found"):
        geocode_city("NonExistentCityXYZ123", session=session)


def test_geocode_city_timeout_error():
    """Network timeouts raise WeatherAPIError."""
    session = MagicMock(spec=requests.Session)
    session.get.side_effect = requests.exceptions.Timeout("Read timed out")

    with pytest.raises(WeatherAPIError, match="timed out"):
        geocode_city("London", timeout=5.0, session=session)


def test_geocode_city_rate_limit_429():
    """HTTP 429 responses raise WeatherAPIError mentioning rate limits."""
    session = _make_mock_session(status_code=429, json_data={})

    with pytest.raises(WeatherAPIError, match="429"):
        geocode_city("London", session=session)


def test_geocode_city_malformed_json():
    """Non-JSON responses raise MalformedAPIResponseError."""
    session = _make_mock_session(
        status_code=200, json_error=ValueError("Invalid JSON")
    )

    with pytest.raises(MalformedAPIResponseError, match="invalid JSON"):
        geocode_city("London", session=session)
