import httpx
import logging
from datetime import datetime, timedelta
from typing import Optional
from config import settings

logger = logging.getLogger(__name__)

class WeatherService:
    """
    Weather data service using Open-Meteo API (free, no API key needed!)
    """
    
    def __init__(self):
        self.lat = settings.WEATHER_LOCATION_LAT
        self.lon = settings.WEATHER_LOCATION_LON
        self.base_url = "https://api.open-meteo.com/v1"
        self._cache = {}
        self._cache_duration = timedelta(hours=1)
    
    async def get_current_weather(self) -> dict:
        """
        Get current weather conditions from Open-Meteo
        
        Returns:
            Weather data dict
        """
        # Check cache
        cache_key = "current"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/forecast",
                    params={
                        "latitude": self.lat,
                        "longitude": self.lon,
                        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
                        "timezone": "auto"
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                # Parse response
                current = data.get("current", {})
                weather = {
                    "temp": round(current.get("temperature_2m", 25), 1),
                    "humidity": round(current.get("relative_humidity_2m", 60), 1),
                    "wind_speed": round(current.get("wind_speed_10m", 10), 1),
                    "precipitation": round(current.get("precipitation", 0), 1),
                    "weather_code": current.get("weather_code", 0),
                    "description": self._get_weather_description(current.get("weather_code", 0)),
                    "icon": self._get_weather_icon(current.get("weather_code", 0))
                }
                
                # Cache result
                self._cache[cache_key] = {
                    "data": weather,
                    "timestamp": datetime.utcnow()
                }
                
                return weather
                
        except Exception as e:
            logger.error(f"Failed to fetch current weather: {e}")
            return self._get_fallback_weather()
    
    async def get_forecast(self, days: int = 7) -> dict:
        """
        Get weather forecast from Open-Meteo
        
        Args:
            days: Number of days to forecast (1-16)
        
        Returns:
            Forecast data dict
        """
        # Check cache
        cache_key = f"forecast_{days}"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/forecast",
                    params={
                        "latitude": self.lat,
                        "longitude": self.lon,
                        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,weather_code,wind_speed_10m_max",
                        "timezone": "auto",
                        "forecast_days": days
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                # Parse forecast
                forecast = self._parse_open_meteo_forecast(data, days)
                
                # Cache result
                self._cache[cache_key] = {
                    "data": forecast,
                    "timestamp": datetime.utcnow()
                }
                
                return forecast
                
        except Exception as e:
            logger.error(f"Failed to fetch forecast: {e}")
            return self._get_fallback_forecast(days)
    
    def _parse_open_meteo_forecast(self, data: dict, days: int) -> dict:
        """
        Parse Open-Meteo forecast response
        """
        daily = data.get("daily", {})
        daily_forecasts = []
        
        for i in range(min(days, len(daily.get("time", [])))):
            day_data = {
                "date": daily["time"][i],
                "tempHigh": round(daily["temperature_2m_max"][i], 1),
                "tempLow": round(daily["temperature_2m_min"][i], 1),
                "temp": round((daily["temperature_2m_max"][i] + daily["temperature_2m_min"][i]) / 2, 1),
                "humidity": 60,  # Open-Meteo doesn't provide daily humidity
                "precipitation_mm": round(daily["precipitation_sum"][i], 1),
                "rainProbability": daily["precipitation_probability_max"][i] if daily.get("precipitation_probability_max") else 0,
                "wind_speed": round(daily["wind_speed_10m_max"][i], 1),
                "weather_code": daily["weather_code"][i],
                "condition": self._get_condition_from_code(daily["weather_code"][i]),
                "icon": self._get_weather_icon(daily["weather_code"][i]),
                "description": self._get_weather_description(daily["weather_code"][i])
            }
            daily_forecasts.append(day_data)
        
        return {
            "tomorrow": daily_forecasts[0] if daily_forecasts else self._get_fallback_day(),
            "next_3_days": daily_forecasts[:3],
            "next_7_days": daily_forecasts,
            "rain_forecast_6h": daily_forecasts[0]["precipitation_mm"] if daily_forecasts else 0,
            "rain_forecast_24h": daily_forecasts[0]["precipitation_mm"] if daily_forecasts else 0
        }
    
    def _get_weather_description(self, code: int) -> str:
        """Get weather description from WMO code"""
        descriptions = {
            0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
            45: "foggy", 48: "depositing rime fog",
            51: "light drizzle", 53: "moderate drizzle", 55: "dense drizzle",
            61: "slight rain", 63: "moderate rain", 65: "heavy rain",
            71: "slight snow", 73: "moderate snow", 75: "heavy snow",
            80: "slight rain showers", 81: "moderate rain showers", 82: "violent rain showers",
            95: "thunderstorm", 96: "thunderstorm with hail"
        }
        return descriptions.get(code, "unknown")
    
    def _get_weather_icon(self, code: int) -> str:
        """Get weather emoji from WMO code"""
        icons = {
            0: "☀️", 1: "🌤️", 2: "⛅", 3: "☁️",
            45: "🌫️", 48: "🌫️",
            51: "🌦️", 53: "🌧️", 55: "🌧️",
            61: "🌧️", 63: "🌧️", 65: "🌧️",
            71: "🌨️", 73: "❄️", 75: "❄️",
            80: "🌦️", 81: "🌧️", 82: "⛈️",
            95: "⛈️", 96: "⛈️"
        }
        return icons.get(code, "🌤️")
    
    def _get_condition_from_code(self, code: int) -> str:
        """Get condition string from WMO code"""
        if code == 0:
            return "sunny"
        elif code in [1, 2]:
            return "partly_cloudy"
        elif code == 3:
            return "cloudy"
        elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
            return "rainy"
        elif code in [71, 73, 75]:
            return "snowy"
        elif code in [95, 96]:
            return "stormy"
        else:
            return "partly_cloudy"
    
    def _parse_forecast(self, data: dict, days: int) -> dict:
        """
        Parse OpenWeatherMap forecast response
        """
        daily_forecasts = []
        current_date = None
        day_data = {
            "temps": [],
            "humidity": [],
            "rain": 0,
            "wind_speeds": []
        }
        
        for item in data["list"]:
            dt = datetime.fromtimestamp(item["dt"])
            date = dt.date()
            
            # New day
            if current_date and date != current_date:
                # Aggregate previous day
                daily_forecasts.append(self._aggregate_day_data(current_date, day_data))
                day_data = {"temps": [], "humidity": [], "rain": 0, "wind_speeds": []}
            
            current_date = date
            
            # Collect data
            day_data["temps"].append(item["main"]["temp"])
            day_data["humidity"].append(item["main"]["humidity"])
            day_data["wind_speeds"].append(item["wind"]["speed"] * 3.6)
            
            if "rain" in item:
                day_data["rain"] += item["rain"].get("3h", 0)
        
        # Add last day
        if current_date:
            daily_forecasts.append(self._aggregate_day_data(current_date, day_data))
        
        # Format response
        result = {
            "tomorrow": daily_forecasts[0] if len(daily_forecasts) > 0 else self._get_fallback_day(),
            "next_3_days": daily_forecasts[:days],
            "rain_forecast_6h": daily_forecasts[0]["precipitation_mm"] if daily_forecasts else 0,
            "rain_forecast_24h": sum(d["precipitation_mm"] for d in daily_forecasts[:1])
        }
        
        return result
    
    def _aggregate_day_data(self, date, data: dict) -> dict:
        """
        Aggregate hourly data into daily summary
        """
        return {
            "date": date.isoformat(),
            "tempHigh": round(max(data["temps"]), 1) if data["temps"] else 25,
            "tempLow": round(min(data["temps"]), 1) if data["temps"] else 18,
            "temp": round(sum(data["temps"]) / len(data["temps"]), 1) if data["temps"] else 22,
            "humidity": round(sum(data["humidity"]) / len(data["humidity"]), 1) if data["humidity"] else 60,
            "precipitation_mm": round(data["rain"], 1),
            "rainProbability": min(100, int(data["rain"] * 20)),  # Rough estimate
            "wind_speed": round(sum(data["wind_speeds"]) / len(data["wind_speeds"]), 1) if data["wind_speeds"] else 10,
            "condition": "rainy" if data["rain"] > 5 else "partly_cloudy" if data["rain"] > 0 else "sunny"
        }
    
    def _is_cache_valid(self, key: str) -> bool:
        """
        Check if cached data is still valid
        """
        if key not in self._cache:
            return False
        
        age = datetime.utcnow() - self._cache[key]["timestamp"]
        return age < self._cache_duration
    
    def _get_fallback_weather(self) -> dict:
        """
        Return fallback weather data when API fails
        """
        logger.warning("Using fallback weather data")
        return {
            "temp": 25,
            "humidity": 60,
            "wind_speed": 10,
            "description": "clear sky",
            "icon": "01d"
        }
    
    def _get_fallback_forecast(self, days: int) -> dict:
        """
        Return fallback forecast data when API fails
        """
        logger.warning("Using fallback forecast data")
        daily = []
        for i in range(days):
            date = (datetime.now() + timedelta(days=i+1)).date()
            daily.append({
                "date": date.isoformat(),
                "tempHigh": 28,
                "tempLow": 18,
                "temp": 23,
                "humidity": 60,
                "precipitation_mm": 0,
                "rainProbability": 10,
                "wind_speed": 10,
                "condition": "sunny"
            })
        
        return {
            "tomorrow": daily[0] if daily else self._get_fallback_day(),
            "next_3_days": daily,
            "rain_forecast_6h": 0,
            "rain_forecast_24h": 0
        }
    
    def _get_fallback_day(self) -> dict:
        """
        Return fallback day data
        """
        return {
            "date": datetime.now().date().isoformat(),
            "tempHigh": 28,
            "tempLow": 18,
            "temp": 23,
            "humidity": 60,
            "precipitation_mm": 0,
            "rainProbability": 10,
            "wind_speed": 10,
            "condition": "sunny"
        }


# Create singleton instance
weather_service = WeatherService()
