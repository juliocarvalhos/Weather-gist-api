from dataclasses import dataclass
from datetime import datetime


@dataclass
class CurrentWeather:
    city: str
    country: str
    temperature: float
    description: str
    measured_at: datetime


@dataclass
class DailyForecast:
    date: datetime
    avg_temperature: float
