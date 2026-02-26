import json
import statistics
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime

from .exceptions import APIKeyError, CityNotFoundError
from .models import CurrentWeather, DailyForecast


class WeatherSDK:
    def __init__(self, api_key: str, base_url: str = "https://api.openweathermap.org/data/2.5"):
        self._api_key = api_key
        self._base_url = base_url

    def _request(self, path: str, params: dict) -> dict:
        params["appid"] = self._api_key
        query = urllib.parse.urlencode(params)
        url = f"{self._base_url}{path}?{query}"
        try:
            with urllib.request.urlopen(url) as response:
                return json.loads(response.read().decode())
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise CityNotFoundError(f"City not found: {params.get('q')}") from exc
            if exc.code == 401:
                raise APIKeyError("Invalid or missing API key.") from exc
            raise

    def get_current_weather(self, city: str) -> CurrentWeather:
        data = self._request("/weather", {"q": city, "units": "metric", "lang": "pt_br"})
        return CurrentWeather(
            city=data["name"],
            country=data["sys"]["country"],
            temperature=data["main"]["temp"],
            description=data["weather"][0]["description"],
            measured_at=datetime.fromtimestamp(data["dt"]),
        )

    def get_5day_forecast(self, city: str) -> list[DailyForecast]:
        data = self._request("/forecast", {"q": city, "units": "metric", "lang": "pt_br"})
        today = datetime.now().date()

        daily: dict[str, list[float]] = defaultdict(list)
        for item in data["list"]:
            dt = datetime.fromtimestamp(item["dt"])
            if dt.date() == today:
                continue
            daily[dt.date()].append(item["main"]["temp"])

        return [
            DailyForecast(date=datetime.combine(date, datetime.min.time()), avg_temperature=statistics.mean(temps))
            for date, temps in sorted(daily.items())
        ]
