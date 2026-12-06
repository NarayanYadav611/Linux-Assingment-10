"""Forecast data parsing, WMO weather code mapping, and terminal formatting."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from weather_cli.exceptions import MalformedAPIResponseError
from weather_cli.geocoding import Location

# Official WMO Weather Interpretation Codes documented by Open-Meteo
WMO_WEATHER_CODES: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


@dataclass(frozen=True)
class DailyForecast:
    """Structured daily forecast record for a single calendar date."""

    date: str
    condition: str
    temp_min: float
    temp_max: float
    precip_prob: Optional[int] = None
    wind_speed_max: Optional[float] = None


def describe_weather_code(code: Any) -> str:
    """Convert an Open-Meteo WMO weather code into a readable description."""
    try:
        numeric_code = int(code)
    except (TypeError, ValueError):
        return "Unknown"
    return WMO_WEATHER_CODES.get(numeric_code, f"Unknown (code {numeric_code})")


def parse_daily_forecast(payload: dict[str, Any]) -> list[DailyForecast]:
    """Extract and validate daily forecast records from an Open-Meteo API payload.

    Args:
        payload: JSON dictionary returned by the Open-Meteo Forecast API.

    Returns:
        A list of DailyForecast objects (one per day returned by the API).

    Raises:
        MalformedAPIResponseError: If required daily fields are missing, empty, or mismatched.
    """
    daily = payload.get("daily")
    if not isinstance(daily, dict):
        raise MalformedAPIResponseError(
            "Forecast response is missing the 'daily' data section."
        )

    dates = daily.get("time")
    codes = daily.get("weather_code")
    mins = daily.get("temperature_2m_min")
    maxs = daily.get("temperature_2m_max")

    required_lists = (dates, codes, mins, maxs)
    if not all(isinstance(field, list) for field in required_lists):
        raise MalformedAPIResponseError(
            "Forecast response is missing required daily lists "
            "(time, weather_code, temperature_2m_min, temperature_2m_max)."
        )

    day_count = len(dates)
    if day_count == 0:
        raise MalformedAPIResponseError("Forecast response contains no forecast days.")

    if not (len(codes) == len(mins) == len(maxs) == day_count):
        raise MalformedAPIResponseError(
            "Forecast daily arrays have mismatched lengths."
        )

    precip_probs = daily.get("precipitation_probability_max")
    wind_speeds = daily.get("wind_speed_10m_max")

    forecasts: list[DailyForecast] = []
    for index in range(day_count):
        try:
            temp_min = float(mins[index])
            temp_max = float(maxs[index])
        except (TypeError, ValueError) as exc:
            raise MalformedAPIResponseError(
                f"Invalid temperature value at forecast index {index}."
            ) from exc

        precip_val: Optional[int] = None
        if isinstance(precip_probs, list) and index < len(precip_probs):
            if precip_probs[index] is not None:
                try:
                    precip_val = int(round(float(precip_probs[index])))
                except (TypeError, ValueError):
                    precip_val = None

        wind_val: Optional[float] = None
        if isinstance(wind_speeds, list) and index < len(wind_speeds):
            if wind_speeds[index] is not None:
                try:
                    wind_val = float(wind_speeds[index])
                except (TypeError, ValueError):
                    wind_val = None

        forecasts.append(
            DailyForecast(
                date=str(dates[index]),
                condition=describe_weather_code(codes[index]),
                temp_min=temp_min,
                temp_max=temp_max,
                precip_prob=precip_val,
                wind_speed_max=wind_val,
            )
        )

    return forecasts


def format_forecast_table(
    location: Location,
    forecasts: list[DailyForecast],
    units: str = "celsius",
    requested_days: int = 5,
) -> str:
    """Format daily forecasts into a readable terminal table.

    Args:
        location: Resolved Location object for the requested city.
        forecasts: Parsed list of DailyForecast entries.
        units: Temperature unit ('celsius' or 'fahrenheit').
        requested_days: Number of days originally requested by the user.

    Returns:
        A formatted multi-line string ready for terminal output.
    """
    normalized_units = units.strip().lower()
    unit_symbol = "°F" if normalized_units == "fahrenheit" else "°C"
    unit_label = "Fahrenheit" if normalized_units == "fahrenheit" else "Celsius"

    condition_width = max(
        len("Condition"),
        *(len(day.condition) for day in forecasts),
    )
    table_width = max(72, 12 + condition_width + 44)
    border = "=" * table_width
    divider = "-" * table_width

    title = f"{len(forecasts)}-DAY WEATHER FORECAST"
    lines = [
        border,
        title.center(table_width),
        border,
        "",
        f"City:        {location.display_name}",
        f"Coordinates: {location.latitude:.4f}, {location.longitude:.4f}",
        f"Units:       {unit_label} ({unit_symbol})",
        "",
        (
            f"{'Date':<12}  "
            f"{'Condition':<{condition_width}}  "
            f"{'Min':>8}  "
            f"{'Max':>8}  "
            f"{'Rain':>6}  "
            f"{'Max Wind':>10}"
        ),
        divider,
    ]

    for day in forecasts:
        min_str = f"{day.temp_min:.1f}{unit_symbol}"
        max_str = f"{day.temp_max:.1f}{unit_symbol}"
        rain_str = f"{day.precip_prob}%" if day.precip_prob is not None else "N/A"
        wind_str = (
            f"{day.wind_speed_max:.1f} km/h"
            if day.wind_speed_max is not None
            else "N/A"
        )
        lines.append(
            f"{day.date:<12}  "
            f"{day.condition:<{condition_width}}  "
            f"{min_str:>8}  "
            f"{max_str:>8}  "
            f"{rain_str:>6}  "
            f"{wind_str:>10}"
        )

    if len(forecasts) < requested_days:
        lines.append("")
        lines.append(
            f"Note: Requested {requested_days} forecast days, "
            f"but the API returned {len(forecasts)} day(s)."
        )

    lines.extend(["", border])
    return "\n".join(lines)
