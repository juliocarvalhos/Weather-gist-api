from datetime import datetime

from sdk.openweathermap.models import CurrentWeather, DailyForecast


def test_current_weather_instantiation():
    measured_at = datetime(2024, 12, 12, 10, 0, 0)
    weather = CurrentWeather(
        city="São Paulo",
        country="BR",
        temperature=34.0,
        description="nublado",
        measured_at=measured_at,
    )

    assert weather.city == "São Paulo"
    assert weather.country == "BR"
    assert weather.temperature == 34.0
    assert weather.description == "nublado"
    assert weather.measured_at == measured_at


def test_daily_forecast_instantiation():
    date = datetime(2024, 12, 13)
    forecast = DailyForecast(date=date, avg_temperature=32.5)

    assert forecast.date == date
    assert forecast.avg_temperature == 32.5


def test_current_weather_fields_are_mutable():
    weather = CurrentWeather(
        city="Brasília",
        country="BR",
        temperature=28.0,
        description="ensolarado",
        measured_at=datetime(2024, 12, 12),
    )
    weather.temperature = 30.0
    assert weather.temperature == 30.0


def test_daily_forecast_fields_are_mutable():
    forecast = DailyForecast(date=datetime(2024, 12, 13), avg_temperature=25.0)
    forecast.avg_temperature = 27.0
    assert forecast.avg_temperature == 27.0
