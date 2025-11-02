from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./wiempower.db"
    
    # MQTT
    MQTT_BROKER_HOST: str = "localhost"
    MQTT_BROKER_PORT: int = 1883
    MQTT_USERNAME: str = ""
    MQTT_PASSWORD: str = ""
    
    # Weather API
    WEATHER_API_KEY: str = ""
    WEATHER_LOCATION_LAT: float = 36.4333  # Zaghouan, Tunisia
    WEATHER_LOCATION_LON: float = 10.1833
    
    # Application
    DEBUG: bool = True
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Security & Authentication
    SECRET_KEY: str = "your-secret-key-change-in-production-use-openssl-rand-hex-32"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Google OAuth
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GOOGLE_REDIRECT_URI: str = "http://localhost:8000/api/auth/google/callback"
    
    # AI Model
    MODEL_PATH: str = "ml/irrigation_model.onnx"
    USE_ML_MODEL: bool = False  # Set to True when model is trained
    
    # Safety Limits
    MAX_DAILY_WATER_LITERS: float = 500
    MIN_PUMP_INTERVAL_MINUTES: int = 30
    DEFAULT_FLOW_RATE_LPM: float = 7.0  # Liters per minute
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
