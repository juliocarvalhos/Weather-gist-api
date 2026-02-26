import os

from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

from app.routes import router
from app.services.github_service import GitHubService
from app.services.weather_service import WeatherService
from sdk.openweathermap import WeatherSDK


def create_app(config: dict = None) -> FastAPI:
    cfg = config or {}
    api_key = cfg.get("OPENWEATHER_API_KEY") or os.environ["OPENWEATHER_API_KEY"]
    github_token = cfg.get("GITHUB_TOKEN") or os.environ["GITHUB_TOKEN"]
    gist_id = cfg.get("GIST_ID") or os.environ["GIST_ID"]

    application = FastAPI(title="Weather Gist API")

    sdk = WeatherSDK(api_key=api_key)
    github_service = GitHubService(token=github_token)
    application.state.weather_service = WeatherService(sdk=sdk, github_service=github_service)
    application.state.gist_id = gist_id

    application.include_router(router)
    return application


app = create_app()
