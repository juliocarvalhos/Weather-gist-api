import json
import urllib.error
import urllib.request
from datetime import datetime
from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from sdk.openweathermap.client import WeatherSDK
from sdk.openweathermap.exceptions import APIKeyError, CityNotFoundError
from sdk.openweathermap.models import CurrentWeather, DailyForecast

FIXTURES_DIR = Path(__file__).parent.parent / "fixtures"


def _make_response(data: dict):
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    mock_resp = MagicMock()
    mock_resp.read.return_value = body
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__ = MagicMock(return_value=False)
    return mock_resp


def _load_fixture(name: str) -> dict:
    return json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))


@pytest.fixture
def sdk():
    return WeatherSDK(api_key="test-key")


class TestGetCurrentWeather:
    def test_returns_current_weather(self, sdk):
        fixture = _load_fixture("weather_current.json")
        with patch("urllib.request.urlopen", return_value=_make_response(fixture)):
            result = sdk.get_current_weather("São Paulo")

        assert isinstance(result, CurrentWeather)
        assert result.city == "São Paulo"
        assert result.country == "BR"
        assert result.temperature == 34.2
        assert result.description == "nublado"
        assert isinstance(result.measured_at, datetime)

    def test_raises_city_not_found_on_404(self, sdk):
        error = urllib.error.HTTPError(url="", code=404, msg="Not Found", hdrs=None, fp=None)
        with patch("urllib.request.urlopen", side_effect=error):
            with pytest.raises(CityNotFoundError):
                sdk.get_current_weather("CidadeInexistente")

    def test_raises_api_key_error_on_401(self, sdk):
        error = urllib.error.HTTPError(url="", code=401, msg="Unauthorized", hdrs=None, fp=None)
        with patch("urllib.request.urlopen", side_effect=error):
            with pytest.raises(APIKeyError):
                sdk.get_current_weather("London")


class TestGet5DayForecast:
    def test_returns_list_of_daily_forecasts(self, sdk):
        fixture = _load_fixture("weather_forecast.json")
        with patch("urllib.request.urlopen", return_value=_make_response(fixture)):
            result = sdk.get_5day_forecast("São Paulo")

        assert isinstance(result, list)
        assert all(isinstance(item, DailyForecast) for item in result)

    def test_excludes_today(self, sdk):
        today_ts = int(datetime.now().replace(hour=12, minute=0, second=0, microsecond=0).timestamp())
        fixture = {
            "list": [
                {"dt": today_ts, "main": {"temp": 99.0}},
                {"dt": 1702512000, "main": {"temp": 30.0}},
                {"dt": 1702522800, "main": {"temp": 32.0}},
            ]
        }
        with patch("urllib.request.urlopen", return_value=_make_response(fixture)):
            result = sdk.get_5day_forecast("São Paulo")

        temps = [r.avg_temperature for r in result]
        assert 99.0 not in temps

    def test_calculates_daily_average_correctly(self, sdk):
        # Use datetimes in the future to avoid matching today, same calendar day
        future_date = datetime(2030, 6, 15, 9, 0, 0)
        future_date2 = datetime(2030, 6, 15, 15, 0, 0)
        day_ts_1 = int(future_date.timestamp())
        day_ts_2 = int(future_date2.timestamp())
        fixture = {
            "list": [
                {"dt": day_ts_1, "main": {"temp": 30.0}},
                {"dt": day_ts_2, "main": {"temp": 34.0}},
            ]
        }
        with patch("urllib.request.urlopen", return_value=_make_response(fixture)):
            result = sdk.get_5day_forecast("São Paulo")

        assert len(result) == 1
        assert result[0].avg_temperature == 32.0

    def test_raises_city_not_found_on_404(self, sdk):
        error = urllib.error.HTTPError(url="", code=404, msg="Not Found", hdrs=None, fp=None)
        with patch("urllib.request.urlopen", side_effect=error):
            with pytest.raises(CityNotFoundError):
                sdk.get_5day_forecast("CidadeInexistente")
