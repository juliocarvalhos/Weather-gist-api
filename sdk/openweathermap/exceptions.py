class WeatherSDKError(Exception):
    """Base exception for OpenWeatherMap SDK errors."""


class CityNotFoundError(WeatherSDKError):
    """Raised when the city is not found (HTTP 404)."""


class APIKeyError(WeatherSDKError):
    """Raised when the API key is invalid or missing (HTTP 401)."""
