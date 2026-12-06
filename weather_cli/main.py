"""Main application orchestration for the Weather CLI."""

from __future__ import annotations

import os
import sys
from typing import Optional, Sequence

from weather_cli.cli import parse_args
from weather_cli.exceptions import WeatherCLIError
from weather_cli.forecast import format_forecast_table, parse_daily_forecast
from weather_cli.geocoding import geocode_city
from weather_cli.weather_api import fetch_daily_forecast


def _get_timeout_from_env(default: float = 10.0) -> float:
    """Read optional HTTP timeout in seconds from WEATHER_API_TIMEOUT."""
    raw = os.getenv("WEATHER_API_TIMEOUT")
    if not raw:
        return default
    try:
        value = float(raw)
        return value if value > 0 else default
    except ValueError:
        return default


def run_cli(argv: Optional[Sequence[str]] = None) -> int:
    """Execute the Weather CLI workflow and return a process exit code."""
    args = parse_args(argv)
    timeout = _get_timeout_from_env()

    try:
        location = geocode_city(args.city, timeout=timeout)
        raw_forecast = fetch_daily_forecast(
            latitude=location.latitude,
            longitude=location.longitude,
            units=args.units,
            days=args.days,
            timeout=timeout,
        )
        daily_forecasts = parse_daily_forecast(raw_forecast)
        output = format_forecast_table(
            location=location,
            forecasts=daily_forecasts,
            units=args.units,
            requested_days=args.days,
        )
        print(output)
        return 0
    except WeatherCLIError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Validation Error: {exc}", file=sys.stderr)
        return 2


def main() -> None:
    """Entry point for running the CLI as a script."""
    sys.exit(run_cli())


if __name__ == "__main__":
    main()
