import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * WeatherWidget - Display current weather from backend
 */
export default function WeatherWidget() {
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchWeather();
    // Refresh every 30 minutes
    const interval = setInterval(fetchWeather, 30 * 60 * 1000);
    return () => clearInterval(interval);
  }, []);

  const fetchWeather = async () => {
    try {
      // Call story/weather endpoint
      const response = await axios.get(`${API_BASE_URL}/api/story/weather`);
      if (response.data?.metrics) {
        setWeather(response.data.metrics);
      }
    } catch (error) {
      console.error('Error fetching weather:', error);
      // Use mock data on error
      setWeather({
        temperature: 28,
        humidity: 65,
        wind_speed: 12,
        precipitation: 0,
        description: 'partly cloudy'
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading || !weather) {
    return null;
  }

  const getWeatherIcon = (temp) => {
    if (temp > 35) return '🔥';
    if (temp > 28) return '☀️';
    if (temp > 20) return '🌤️';
    if (temp > 15) return '⛅';
    return '☁️';
  };

  return (
    <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-2xl p-5 shadow-md border-2 border-blue-200">
      <div className="flex items-center justify-between">
        {/* Icon & Temp */}
        <div className="flex items-center gap-4">
          <div className="text-6xl">
            {getWeatherIcon(weather.temperature)}
          </div>
          <div>
            <p className="text-4xl font-bold text-gray-800">
              {Math.round(weather.temperature)}°
            </p>
            <p className="text-sm text-gray-600" dir="rtl">
              الحرارة
            </p>
          </div>
        </div>

        {/* Weather Details */}
        <div className="text-right space-y-2">
          {weather.humidity && (
            <div className="flex items-center gap-2 justify-end">
              <span className="text-gray-700 font-medium">
                {Math.round(weather.humidity)}%
              </span>
              <span className="text-xl">💧</span>
            </div>
          )}
          {weather.wind_speed && (
            <div className="flex items-center gap-2 justify-end">
              <span className="text-gray-700 font-medium">
                {Math.round(weather.wind_speed)} km/h
              </span>
              <span className="text-xl">💨</span>
            </div>
          )}
          {weather.description && (
            <p className="text-xs text-gray-600 capitalize">
              {weather.description}
            </p>
          )}
        </div>
      </div>

      {/* Rain Alert */}
      {weather.precipitation > 0 && (
        <div className="mt-3 bg-blue-200 rounded-lg p-2 flex items-center gap-2">
          <span className="text-xl">🌧️</span>
          <p className="text-sm text-gray-700 font-medium" dir="rtl">
            شتي: {weather.precipitation} mm
          </p>
        </div>
      )}
    </div>
  );
}
