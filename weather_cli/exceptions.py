"""Custom exception hierarchy for the Weather CLI application."""


class WeatherCLIError(Exception):
    """Base exception for all Weather CLI application errors."""


class CityNotFoundError(WeatherCLIError):
    """Raised when the geocoding service cannot find a matching city."""


class WeatherAPIError(WeatherCLIError):
    """Raised when an HTTP, network, timeout, or API service error occurs."""


class MalformedAPIResponseError(WeatherCLIError):
    """Raised when the API returns invalid JSON or missing required fields."""
