from fastapi import APIRouter, HTTPException
from services.weather_service import WeatherService
from schemas import WeatherForecastResponse

router = APIRouter()
weather_service = WeatherService()

@router.get("/current")
async def get_current_weather():
    """
    Get current weather conditions
    """
    try:
        weather = await weather_service.get_current_weather()
        return weather
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather: {str(e)}")


@router.get("/forecast", response_model=WeatherForecastResponse)
async def get_weather_forecast(days: int = 3):
    """
    Get weather forecast
    
    Args:
        days: Number of days to forecast (1-5)
    """
    if days < 1 or days > 5:
        raise HTTPException(status_code=400, detail="Days must be between 1 and 5")
    
    try:
        forecast = await weather_service.get_forecast(days)
        return forecast
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch forecast: {str(e)}")
