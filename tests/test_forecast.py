"""Unit tests for forecast processing, terminal formatting, and CLI parsing."""

import pytest

from weather_cli.cli import parse_args
from weather_cli.exceptions import MalformedAPIResponseError
from weather_cli.forecast import (
    DailyForecast,
    describe_weather_code,
    format_forecast_table,
    parse_daily_forecast,
)
from weather_cli.geocoding import Location


def test_parse_daily_forecast_five_days():
    """Valid 5-day payload parses into five DailyForecast records."""
    payload = {
        "daily": {
            "time": [
                "2026-12-06",
                "2026-12-07",
                "2026-12-08",
                "2026-12-09",
                "2026-12-10",
            ],
            "weather_code": [0, 1, 2, 61, 95],
            "temperature_2m_min": [22.0, 23.1, 22.8, 21.5, 21.0],
            "temperature_2m_max": [31.5, 32.0, 30.8, 29.0, 28.5],
            "precipitation_probability_max": [0, 10, 20, 80, 90],
            "wind_speed_10m_max": [12.4, 14.0, 15.2, 22.1, 28.5],
        }
    }

    forecasts = parse_daily_forecast(payload)

    assert len(forecasts) == 5
    assert forecasts[0] == DailyForecast(
        date="2026-12-06",
        condition="Clear sky",
        temp_min=22.0,
        temp_max=31.5,
        precip_prob=0,
        wind_speed_max=12.4,
    )
    assert forecasts[3].condition == "Slight rain"
    assert forecasts[4].condition == "Thunderstorm"


def test_parse_daily_forecast_missing_daily_section():
    """Payload without 'daily' key raises MalformedAPIResponseError."""
    with pytest.raises(MalformedAPIResponseError, match="missing the 'daily'"):
        parse_daily_forecast({"latitude": 19.07})


def test_parse_daily_forecast_mismatched_lengths():
    """Mismatched daily array lengths raise MalformedAPIResponseError."""
    payload = {
        "daily": {
            "time": ["2026-12-06", "2026-12-07"],
            "weather_code": [0],
            "temperature_2m_min": [20.0, 21.0],
            "temperature_2m_max": [30.0, 31.0],
        }
    }
    with pytest.raises(MalformedAPIResponseError, match="mismatched lengths"):
        parse_daily_forecast(payload)


def test_format_forecast_table_celsius_and_partial_days():
    """Table formatting renders Celsius symbols and notes partial forecast days."""
    location = Location(
        name="Mumbai",
        latitude=19.07283,
        longitude=72.88261,
        country="India",
        admin1="Maharashtra",
    )
    forecasts = [
        DailyForecast("2026-12-06", "Clear sky", 23.0, 31.0, 0, 12.5),
        DailyForecast("2026-12-07", "Mainly clear", 24.0, 32.0, 5, 13.0),
    ]

    output = format_forecast_table(
        location, forecasts, units="celsius", requested_days=5
    )

    assert "2-DAY WEATHER FORECAST" in output
    assert "Mumbai, Maharashtra, India" in output
    assert "Celsius (°C)" in output
    assert "23.0°C" in output
    assert "31.0°C" in output
    assert "Requested 5 forecast days, but the API returned 2 day(s)." in output


def test_format_forecast_table_fahrenheit():
    """Table formatting renders Fahrenheit symbols properly."""
    location = Location(
        name="London",
        latitude=51.5085,
        longitude=-0.1257,
        country="United Kingdom",
        admin1="England",
    )
    forecasts = [
        DailyForecast("2026-12-06", "Partly cloudy", 42.1, 51.4, 30, 18.2),
    ]

    output = format_forecast_table(
        location, forecasts, units="fahrenheit", requested_days=1
    )

    assert "Fahrenheit (°F)" in output
    assert "42.1°F" in output
    assert "51.4°F" in output


def test_describe_weather_code_unknown():
    """Unknown numeric WMO codes fall back cleanly without crashing."""
    assert describe_weather_code(999) == "Unknown (code 999)"
    assert describe_weather_code(None) == "Unknown"


def test_cli_parse_args_valid_and_defaults():
    """CLI parses required city, default units, and city names with spaces."""
    args_default = parse_args(["--city", "Mumbai"])
    assert args_default.city == "Mumbai"
    assert args_default.units == "celsius"
    assert args_default.days == 5

    args_spaces = parse_args(["--city", "New York", "--units", "Fahrenheit"])
    assert args_spaces.city == "New York"
    assert args_spaces.units == "fahrenheit"


def test_cli_parse_args_invalid_units_and_missing_city():
    """CLI rejects invalid units and missing required --city argument."""
    with pytest.raises(SystemExit) as exc_units:
        parse_args(["--city", "London", "--units", "kelvin"])
    assert exc_units.value.code == 2

    with pytest.raises(SystemExit) as exc_city:
        parse_args(["--units", "celsius"])
    assert exc_city.value.code == 2
