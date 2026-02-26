from datetime import datetime

import pytest

from app.formatters import build_comment
from sdk.openweathermap.models import CurrentWeather, DailyForecast


def make_current(city="São Paulo", temperature=34.0, description="nublado", day=12):
    return CurrentWeather(
        city=city,
        country="BR",
        temperature=temperature,
        description=description,
        measured_at=datetime(2024, 12, day),
    )


def make_forecast(temps_and_days: list[tuple[float, int]]) -> list[DailyForecast]:
    return [
        DailyForecast(date=datetime(2024, 12, day), avg_temperature=temp)
        for temp, day in temps_and_days
    ]


class TestBuildComment:
    def test_matches_challenge_example(self):
        current = make_current(temperature=34.0, description="nublado", day=12)
        forecast = make_forecast([(32.0, 13), (25.0, 14), (29.0, 15), (33.0, 16), (28.0, 17)])

        result = build_comment(current, forecast)

        assert result == (
            "34°C e nublado em São Paulo em 12/12. "
            "Média para os próximos dias: 32°C em 13/12, 25°C em 14/12, "
            "29°C em 15/12, 33°C em 16/12 e 28°C em 17/12."
        )

    def test_unicode_city_name(self):
        current = make_current(city="Brasília", temperature=28.0, description="ensolarado", day=5)
        forecast = make_forecast([(27.0, 6)])

        result = build_comment(current, forecast)

        assert "Brasília" in result

    def test_temperature_rounded_to_integer(self):
        current = make_current(temperature=33.7, day=12)
        forecast = make_forecast([(31.4, 13)])

        result = build_comment(current, forecast)

        assert "34°C" in result
        assert "31°C" in result

    def test_last_forecast_preceded_by_e(self):
        current = make_current(day=12)
        forecast = make_forecast([(30.0, 13), (28.0, 14), (25.0, 15)])

        result = build_comment(current, forecast)

        assert "e 25°C em 15/12." in result

    def test_single_forecast_item(self):
        current = make_current(day=12)
        forecast = make_forecast([(30.0, 13)])

        result = build_comment(current, forecast)

        assert "Média para os próximos dias: 30°C em 13/12." in result

    def test_no_side_effects(self):
        current = make_current(temperature=20.0, day=1)
        forecast = make_forecast([(18.0, 2)])

        build_comment(current, forecast)

        assert current.temperature == 20.0
        assert forecast[0].avg_temperature == 18.0
