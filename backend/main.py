from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from routers import sensors, irrigation, dashboard, weather, websocket, preferences, notifications, crops, insights, analytics, story, auth, mock_auth
from services.mqtt_handler import mqtt_handler
from database import engine, Base
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup
    logger.info("Starting WiEmpower Backend...")
    
    # Connect to MQTT broker
    try:
        await mqtt_handler.connect()
        logger.info("MQTT handler initialized")
    except Exception as e:
        logger.error(f"Failed to connect to MQTT: {e}")
    
    # Initialize database with default data
    init_database()
    
    yield
    
    # Shutdown
    logger.info("Shutting down WiEmpower Backend...")
    await mqtt_handler.disconnect()

# Create FastAPI app
app = FastAPI(
    title="WiEmpower Smart Irrigation API",
    description="Backend API for smart irrigation system designed for farmers in rural Tunisia",
    version="2.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication routers (MUST be first - no auth required)
app.include_router(mock_auth.router, prefix="/api/auth1", tags=["Authentication"])
app.include_router(auth.router, prefix="/api/auth2", tags=["Authentication (Alternative)"])

# Include routers (all protected by authentication)
app.include_router(sensors.router, prefix="/api/sensors", tags=["Sensors"])
app.include_router(irrigation.router, prefix="/api/irrigation", tags=["Irrigation"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
app.include_router(weather.router, prefix="/api/weather", tags=["Weather"])
app.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])

# User-centric routers
app.include_router(preferences.router, prefix="/api/preferences", tags=["Preferences"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["Notifications"])
app.include_router(crops.router, prefix="/api/crops", tags=["Crops"])
app.include_router(insights.router, prefix="/api/insights", tags=["Insights"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])

# Story router (Tunisian dialect storytelling)
app.include_router(story.router, prefix="/api/story", tags=["Story"])

@app.get("/")
def root():
    """
    Root endpoint - API status
    """
    return {
        "status": "online",
        "service": "WiEmpower Smart Irrigation API",
        "version": "3.0.0",
        "description": "User-centric smart irrigation system for farmers"
    }

@app.get("/health")
def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "mqtt_connected": mqtt_handler.is_connected(),
        "database": "connected"
    }

@app.get("/api/info")
def api_info():
    """
    API information and available endpoints
    """
    return {
        "api_version": "3.0.0",
        "total_endpoints": 50,
        "categories": {
            "sensors": "Sensor data management",
            "irrigation": "Irrigation control and scheduling",
            "dashboard": "Dashboard metrics and monitoring",
            "weather": "Weather data and forecasts",
            "preferences": "User settings and preferences",
            "notifications": "Notifications and alerts",
            "crops": "Crop management",
            "insights": "AI insights and recommendations",
            "analytics": "Usage analytics and cost tracking"
        },
        "endpoints": {
            "sensors": {
                "POST /api/sensors/ingest": "Ingest sensor data",
                "GET /api/sensors/latest/{node_id}": "Get latest reading",
                "GET /api/sensors/history/{node_id}": "Get sensor history",
                "GET /api/sensors/stats/{node_id}": "Get sensor statistics"
            },
            "irrigation": {
                "GET /api/irrigation/recommend": "Get AI recommendation",
                "POST /api/irrigation/start": "Start irrigation",
                "POST /api/irrigation/stop/{event_id}": "Stop irrigation",
                "GET /api/irrigation/active": "Get active irrigation",
                "GET /api/irrigation/history": "Get irrigation history"
            },
            "dashboard": {
                "GET /api/dashboard/current": "Get current dashboard data",
                "GET /api/dashboard/monitor": "Get monitoring data",
                "GET /api/dashboard/summary": "Get summary statistics"
            },
            "weather": {
                "GET /api/weather/current": "Get current weather",
                "GET /api/weather/forecast": "Get weather forecast"
            },
            "preferences": {
                "GET /api/preferences": "Get user preferences",
                "PUT /api/preferences": "Update preferences",
                "GET /api/preferences/irrigation-schedule": "Get irrigation schedule",
                "PUT /api/preferences/irrigation-schedule": "Update schedule"
            },
            "notifications": {
                "GET /api/notifications": "Get notifications",
                "POST /api/notifications/{id}/read": "Mark as read",
                "GET /api/notifications/alerts/active": "Get active alerts",
                "GET /api/notifications/unread-count": "Get unread count"
            },
            "crops": {
                "GET /api/crops": "Get all crops",
                "POST /api/crops": "Add new crop",
                "GET /api/crops/{id}": "Get crop details",
                "PUT /api/crops/{id}": "Update crop",
                "GET /api/crops/{id}/irrigation-history": "Get crop irrigation history",
                "GET /api/crops/{id}/recommendations": "Get crop recommendations"
            },
            "insights": {
                "GET /api/insights/today": "Get today's insights",
                "GET /api/insights/weekly-report": "Get weekly report",
                "GET /api/insights/anomalies": "Detect anomalies",
                "GET /api/insights/achievements": "Get achievements"
            },
            "analytics": {
                "GET /api/analytics/water-usage": "Water usage and cost",
                "GET /api/analytics/crop-yield": "Crop yield analysis",
                "GET /api/analytics/system-performance": "System performance",
                "GET /api/analytics/environmental-impact": "Environmental impact",
                "GET /api/analytics/cost-benefit": "Cost-benefit analysis"
            },
            "websocket": {
                "WS /ws/live": "Real-time updates via WebSocket"
            }
        },
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        }
    }

def init_database():
    """
    Initialize database with default data
    """
    from database import SessionLocal
    from models import CropConfiguration, UserPreference
    
    db = SessionLocal()
    
    try:
        # Check if crop configs exist
        existing = db.query(CropConfiguration).first()
        if not existing:
            logger.info("Initializing crop configurations...")
            
            crops = [
                CropConfiguration(
                    crop_name="tomatoes",
                    optimal_moisture_min=50,
                    optimal_moisture_max=70,
                    critical_moisture_threshold=40,
                    kc_initial=0.6,
                    kc_mid=1.15,
                    kc_late=0.8,
                    initial_stage_days=30,
                    development_stage_days=40,
                    mid_stage_days=45,
                    late_stage_days=30,
                    soil_type="loam"
                ),
                CropConfiguration(
                    crop_name="onions",
                    optimal_moisture_min=45,
                    optimal_moisture_max=65,
                    critical_moisture_threshold=35,
                    kc_initial=0.5,
                    kc_mid=1.05,
                    kc_late=0.75,
                    initial_stage_days=25,
                    development_stage_days=35,
                    mid_stage_days=50,
                    late_stage_days=40,
                    soil_type="loam"
                ),
                CropConfiguration(
                    crop_name="mint",
                    optimal_moisture_min=60,
                    optimal_moisture_max=80,
                    critical_moisture_threshold=50,
                    kc_initial=0.6,
                    kc_mid=1.1,
                    kc_late=1.0,
                    initial_stage_days=20,
                    development_stage_days=30,
                    mid_stage_days=40,
                    late_stage_days=25,
                    soil_type="loam"
                )
            ]
            
            for crop in crops:
                db.add(crop)
            
            db.commit()
            logger.info("Crop configurations initialized")
        
        # Check if user preferences exist
        user_pref = db.query(UserPreference).filter(UserPreference.user_id == "mabrouka").first()
        if not user_pref:
            logger.info("Initializing user preferences...")
            
            pref = UserPreference(
                user_id="mabrouka",
                auto_irrigation_enabled=False,
                require_approval=True,
                notify_on_irrigation=True,
                notify_on_alert=True,
                notification_method="app",
                max_daily_water_liters=500,
                min_pump_interval_minutes=30,
                field_name="My Tomato Field",
                crop_type="tomatoes",
                field_size_hectares=0.5,
                location="Zaghouan, Tunisia"
            )
            
            db.add(pref)
            db.commit()
            logger.info("User preferences initialized")
            
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
