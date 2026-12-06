"""Command-line argument parsing for the Weather CLI application."""

from __future__ import annotations

import argparse
from typing import Optional, Sequence

VALID_UNITS = ("celsius", "fahrenheit")


def _validate_city(value: str) -> str:
    """Validate that the city name is not empty or whitespace-only."""
    cleaned = value.strip()
    if not cleaned:
        raise argparse.ArgumentTypeError("City name cannot be empty.")
    return cleaned


def _validate_units(value: str) -> str:
    """Validate and normalize temperature units (case-insensitive)."""
    normalized = value.strip().lower()
    if normalized not in VALID_UNITS:
        valid_list = ", ".join(VALID_UNITS)
        raise argparse.ArgumentTypeError(
            f"Invalid units '{value}'. Choose from: {valid_list}."
        )
    return normalized


def _validate_days(value: str) -> int:
    """Validate the number of forecast days (1 to 16)."""
    try:
        days = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Days must be an integer.") from exc

    if not 1 <= days <= 16:
        raise argparse.ArgumentTypeError("Days must be between 1 and 16.")
    return days


def build_parser() -> argparse.ArgumentParser:
    """Build and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="weather-cli",
        description="Fetch and display a 5-day weather forecast using the Open-Meteo API.",
        epilog=(
            "Examples:\n"
            "  python main.py --city Mumbai --units celsius\n"
            "  python main.py --city London --units fahrenheit\n"
            '  python main.py --city "New York" --units celsius'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--city",
        "-c",
        required=True,
        type=_validate_city,
        help='City name to fetch the forecast for (wrap names with spaces in quotes, e.g. "New York").',
    )
    parser.add_argument(
        "--units",
        "-u",
        default="celsius",
        type=_validate_units,
        help="Temperature units: celsius or fahrenheit (default: celsius).",
    )
    parser.add_argument(
        "--days",
        "-d",
        default=5,
        type=_validate_days,
        help="Number of forecast days to display, from 1 to 16 (default: 5).",
    )
    return parser


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parse command-line arguments and return the populated Namespace."""
    parser = build_parser()
    return parser.parse_args(argv)
