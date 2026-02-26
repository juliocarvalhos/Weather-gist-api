from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.routes import router
from app.services.weather_service import WeatherService
from sdk.openweathermap.exceptions import APIKeyError, CityNotFoundError

FAKE_GIST_ID = "test-gist-id"
FAKE_RESULT = {
    "comment": "15°C e cloudy em London em 12/12. Média para os próximos dias: 14°C em 13/12.",
    "comment_url": "https://gist.github.com/comment/abc",
    "city": "London",
    "country": "GB",
}


def make_test_app(service: WeatherService, gist_id: str = FAKE_GIST_ID) -> FastAPI:
    application = FastAPI()
    application.state.weather_service = service
    application.state.gist_id = gist_id
    application.include_router(router)
    return application


@pytest.fixture
def mock_service():
    svc = MagicMock(spec=WeatherService)
    svc.post_weather_to_gist.return_value = FAKE_RESULT
    return svc


@pytest.fixture
def client(mock_service):
    return TestClient(make_test_app(mock_service))


class TestWeatherRoute:
    def test_returns_200_with_correct_structure(self, client):
        response = client.get("/weather?city=London")
        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"comment", "comment_url", "city", "country"}

    def test_missing_city_returns_422(self, client):
        response = client.get("/weather")
        assert response.status_code == 422

    def test_city_not_found_returns_404(self, mock_service):
        mock_service.post_weather_to_gist.side_effect = CityNotFoundError("not found")
        c = TestClient(make_test_app(mock_service))
        response = c.get("/weather?city=CidadeInexistente")
        assert response.status_code == 404

    def test_api_key_error_returns_500(self, mock_service):
        mock_service.post_weather_to_gist.side_effect = APIKeyError("bad key")
        c = TestClient(make_test_app(mock_service))
        response = c.get("/weather?city=London")
        assert response.status_code == 500

    def test_gist_id_via_query_param(self, mock_service):
        c = TestClient(make_test_app(mock_service))
        c.get("/weather?city=London&gist_id=custom-gist")
        mock_service.post_weather_to_gist.assert_called_once_with("London", "custom-gist")

    def test_gist_id_fallback_to_env(self, mock_service):
        c = TestClient(make_test_app(mock_service, gist_id="env-gist-id"))
        c.get("/weather?city=London")
        mock_service.post_weather_to_gist.assert_called_once_with("London", "env-gist-id")
