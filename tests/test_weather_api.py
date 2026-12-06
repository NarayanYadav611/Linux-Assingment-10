"""Unit tests for the weather forecast API client (mocked HTTP responses)."""

from unittest.mock import MagicMock

import pytest
import requests

from weather_cli.exceptions import MalformedAPIResponseError, WeatherAPIError
from weather_cli.weather_api import fetch_daily_forecast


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


def test_fetch_daily_forecast_celsius_success():
    """Forecast request sends celsius parameter and returns parsed JSON."""
    mock_payload = {
        "daily": {
            "time": ["2026-12-06", "2026-12-07"],
            "weather_code": [0, 1],
            "temperature_2m_min": [22.5, 23.0],
            "temperature_2m_max": [31.2, 32.0],
        }
    }
    session = _make_mock_session(status_code=200, json_data=mock_payload)

    result = fetch_daily_forecast(
        19.07283, 72.88261, units="celsius", days=5, session=session
    )

    assert result == mock_payload
    _, kwargs = session.get.call_args
    assert kwargs["params"]["temperature_unit"] == "celsius"
    assert kwargs["params"]["forecast_days"] == 5
    assert kwargs["params"]["timezone"] == "auto"


def test_fetch_daily_forecast_fahrenheit_success():
    """Forecast request sends fahrenheit parameter when requested."""
    mock_payload = {
        "daily": {
            "time": ["2026-12-06"],
            "weather_code": [3],
            "temperature_2m_min": [41.0],
            "temperature_2m_max": [50.2],
        }
    }
    session = _make_mock_session(status_code=200, json_data=mock_payload)

    result = fetch_daily_forecast(
        51.5085, -0.1257, units="fahrenheit", days=5, session=session
    )

    assert result == mock_payload
    _, kwargs = session.get.call_args
    assert kwargs["params"]["temperature_unit"] == "fahrenheit"


def test_fetch_daily_forecast_invalid_units():
    """Unsupported unit values raise ValueError before any network call."""
    session = MagicMock(spec=requests.Session)

    with pytest.raises(ValueError, match="Unsupported temperature unit"):
        fetch_daily_forecast(51.5085, -0.1257, units="kelvin", session=session)

    session.get.assert_not_called()


def test_fetch_daily_forecast_connection_error():
    """Network connection errors raise WeatherAPIError."""
    session = MagicMock(spec=requests.Session)
    session.get.side_effect = requests.exceptions.ConnectionError("Network down")

    with pytest.raises(WeatherAPIError, match="Unable to connect"):
        fetch_daily_forecast(51.5085, -0.1257, session=session)


def test_fetch_daily_forecast_http_500_error():
    """HTTP 500 server responses raise WeatherAPIError."""
    session = _make_mock_session(status_code=500, json_data={})

    with pytest.raises(WeatherAPIError, match="HTTP 500"):
        fetch_daily_forecast(51.5085, -0.1257, session=session)


def test_fetch_daily_forecast_api_error_flag():
    """API payloads with error=True raise WeatherAPIError with the reason."""
    session = _make_mock_session(
        status_code=200,
        json_data={"error": True, "reason": "Latitude must be in range -90 to 90"},
    )

    with pytest.raises(WeatherAPIError, match="Latitude must be in range"):
        fetch_daily_forecast(999.0, 0.0, session=session)


def test_fetch_daily_forecast_invalid_json():
    """Malformed JSON responses raise MalformedAPIResponseError."""
    session = _make_mock_session(
        status_code=200, json_error=ValueError("Not JSON")
    )

    with pytest.raises(MalformedAPIResponseError, match="invalid JSON"):
        fetch_daily_forecast(51.5085, -0.1257, session=session)
