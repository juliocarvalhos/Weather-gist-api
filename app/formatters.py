from sdk.openweathermap.models import CurrentWeather, DailyForecast


def _fmt_date(dt) -> str:
    return f"{dt.day}/{dt.month:02d}"


def build_comment(current: CurrentWeather, forecast: list[DailyForecast]) -> str:
    temp = round(current.temperature)
    current_date = _fmt_date(current.measured_at)

    parts = [f"{round(item.avg_temperature)}°C em {_fmt_date(item.date)}" for item in forecast]

    if not parts:
        return f"{temp}°C e {current.description} em {current.city} em {current_date}."

    *body, last = parts
    forecast_str = (", ".join(body) + f" e {last}") if body else last

    return (
        f"{temp}°C e {current.description} em {current.city} em {current_date}. "
        f"Média para os próximos dias: {forecast_str}."
    )
