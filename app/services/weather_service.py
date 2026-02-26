from app.formatters import build_comment
from app.services.github_service import GitHubService
from sdk.openweathermap import WeatherSDK


class WeatherService:
    def __init__(self, sdk: WeatherSDK, github_service: GitHubService):
        self._sdk = sdk
        self._github_service = github_service

    def post_weather_to_gist(self, city: str, gist_id: str) -> dict:
        current = self._sdk.get_current_weather(city)
        forecast = self._sdk.get_5day_forecast(city)
        comment = build_comment(current, forecast)
        comment_url = self._github_service.post_gist_comment(gist_id, comment)
        return {
            "comment": comment,
            "comment_url": comment_url,
            "city": current.city,
            "country": current.country,
        }
