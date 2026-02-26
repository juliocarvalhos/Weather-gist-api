from datetime import datetime
from unittest.mock import MagicMock

import pytest

from app.services.weather_service import WeatherService
from sdk.openweathermap.models import CurrentWeather, DailyForecast


@pytest.fixture
def current():
    return CurrentWeather(
        city="London",
        country="GB",
        temperature=15.0,
        description="cloudy",
        measured_at=datetime(2024, 12, 12),
    )


@pytest.fixture
def forecast():
    return [
        DailyForecast(date=datetime(2024, 12, 13), avg_temperature=14.0),
        DailyForecast(date=datetime(2024, 12, 14), avg_temperature=12.0),
    ]


@pytest.fixture
def service(current, forecast):
    mock_sdk = MagicMock()
    mock_sdk.get_current_weather.return_value = current
    mock_sdk.get_5day_forecast.return_value = forecast

    mock_github = MagicMock()
    mock_github.post_gist_comment.return_value = "https://gist.github.com/comment/abc"

    return WeatherService(sdk=mock_sdk, github_service=mock_github), mock_sdk, mock_github


class TestWeatherService:
    def test_calls_sdk_with_city(self, service, current, forecast):
        svc, mock_sdk, _ = service
        svc.post_weather_to_gist("London", "gist-123")
        mock_sdk.get_current_weather.assert_called_once_with("London")
        mock_sdk.get_5day_forecast.assert_called_once_with("London")

    def test_calls_github_with_comment_and_gist_id(self, service):
        svc, _, mock_github = service
        svc.post_weather_to_gist("London", "gist-123")
        args = mock_github.post_gist_comment.call_args
        assert args[0][0] == "gist-123"
        assert isinstance(args[0][1], str)
        assert len(args[0][1]) > 0

    def test_returns_correct_structure(self, service):
        svc, _, _ = service
        result = svc.post_weather_to_gist("London", "gist-123")
        assert set(result.keys()) == {"comment", "comment_url", "city", "country"}

    def test_returns_city_and_country_from_sdk(self, service):
        svc, _, _ = service
        result = svc.post_weather_to_gist("London", "gist-123")
        assert result["city"] == "London"
        assert result["country"] == "GB"

    def test_returns_comment_url_from_github(self, service):
        svc, _, _ = service
        result = svc.post_weather_to_gist("London", "gist-123")
        assert result["comment_url"] == "https://gist.github.com/comment/abc"
