import logging
import traceback

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

logger = logging.getLogger(__name__)

from app.services.weather_service import WeatherService
from sdk.openweathermap.exceptions import APIKeyError, CityNotFoundError

router = APIRouter()


class WeatherResponse(BaseModel):
    comment: str
    comment_url: str
    city: str
    country: str


def get_weather_service(request: Request) -> WeatherService:
    return request.app.state.weather_service


@router.get("/weather", response_model=WeatherResponse)
def get_weather(
    city: str,
    gist_id: str = None,
    request: Request = None,
    service: WeatherService = Depends(get_weather_service),
):
    resolved_gist_id = gist_id or request.app.state.gist_id
    try:
        result = service.post_weather_to_gist(city, resolved_gist_id)
    except CityNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except APIKeyError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        logger.error("Unexpected error:\n%s", traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return result
