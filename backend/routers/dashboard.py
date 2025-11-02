from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List

from database import get_db
from models import SensorReading, IrrigationEvent, UserPreference
from schemas import DashboardCurrentResponse, MonitorDataResponse
from services.weather_service import WeatherService
from utils.calculator import get_moisture_status

router = APIRouter()
weather_service = WeatherService()

@router.get("/current", response_model=DashboardCurrentResponse)
async def get_current_dashboard(db: Session = Depends(get_db)):
    """
    Get current dashboard data for the main view
    
    Returns all data needed for the dashboard page:
    - Current soil moisture
    - Pump status
    - Last watered time
    - Temperature
    - Weather forecast
    """
    # Get latest sensor reading
    latest = db.query(SensorReading)\
        .filter(SensorReading.node_id == "soil_1")\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    if not latest:
        raise HTTPException(status_code=404, detail="No sensor data available")
    
    # Get pump status
    active_irrigation = db.query(IrrigationEvent)\
        .filter(IrrigationEvent.status == "active")\
        .first()
    
    pump_status = "on" if active_irrigation else "off"
    
    # Get last watered time
    last_irrigation = db.query(IrrigationEvent)\
        .filter(IrrigationEvent.status == "completed")\
        .order_by(IrrigationEvent.end_time.desc())\
        .first()
    
    last_watered = last_irrigation.end_time.isoformat() if last_irrigation else None
    
    # Get weather forecast
    weather = await weather_service.get_forecast()
    
    # Get user preferences for field name
    user_pref = db.query(UserPreference)\
        .filter(UserPreference.user_id == "mabrouka")\
        .first()
    
    field_name = user_pref.field_name if user_pref else "My Tomato Field"
    
    return {
        "soilMoisture": round(latest.moisture_percent, 1),
        "status": get_moisture_status(latest.moisture_percent),
        "pumpStatus": pump_status,
        "lastWatered": last_watered,
        "temperature": round(latest.temperature_celsius, 1) if latest.temperature_celsius else 25,
        "weatherForecast": weather,
        "fieldName": field_name
    }


@router.get("/monitor", response_model=MonitorDataResponse)
async def get_monitor_data(
    period: str = "today",
    db: Session = Depends(get_db)
):
    """
    Get monitoring data for charts and statistics
    
    Args:
        period: Time period (today, 7days, 30days)
    """
    # Determine time range
    if period == "today":
        since = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "7days":
        since = datetime.utcnow() - timedelta(days=7)
    elif period == "30days":
        since = datetime.utcnow() - timedelta(days=30)
    else:
        since = datetime.utcnow() - timedelta(days=1)
    
    # Get moisture history
    readings = db.query(SensorReading)\
        .filter(
            SensorReading.node_id == "soil_1",
            SensorReading.timestamp >= since
        )\
        .order_by(SensorReading.timestamp.asc())\
        .all()
    
    moisture_history = [
        {
            "timestamp": r.timestamp.isoformat(),
            "value": round(r.moisture_percent, 1)
        }
        for r in readings
    ]
    
    # Get water usage (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    water_usage = []
    
    for i in range(7):
        day = seven_days_ago + timedelta(days=i)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        total = db.query(func.sum(IrrigationEvent.actual_volume_liters))\
            .filter(
                IrrigationEvent.start_time >= day_start,
                IrrigationEvent.start_time < day_end,
                IrrigationEvent.status == "completed"
            )\
            .scalar() or 0
        
        water_usage.append({
            "day": day.strftime("%a"),
            "liters": round(total, 1)
        })
    
    # Calculate statistics
    avg_moisture = db.query(func.avg(SensorReading.moisture_percent))\
        .filter(
            SensorReading.node_id == "soil_1",
            SensorReading.timestamp >= since
        )\
        .scalar() or 0
    
    total_water = sum(d["liters"] for d in water_usage)
    
    last_irrigation = db.query(IrrigationEvent)\
        .filter(IrrigationEvent.status == "completed")\
        .order_by(IrrigationEvent.end_time.desc())\
        .first()
    
    days_since_watering = 0
    if last_irrigation:
        days_since_watering = (datetime.utcnow() - last_irrigation.end_time).days
    
    # Get current conditions
    latest = db.query(SensorReading)\
        .filter(SensorReading.node_id == "soil_1")\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    current_conditions = {
        "temperature": round(latest.temperature_celsius, 1) if latest and latest.temperature_celsius else 25,
        "humidity": 45,  # Would come from weather API
        "soilType": "Clay-Loam",
        "cropHealth": "healthy" if avg_moisture > 50 else "attention"
    }
    
    return {
        "moistureHistory": moisture_history,
        "waterUsage": water_usage,
        "stats": {
            "avgMoisture": round(avg_moisture, 1),
            "totalWaterUsed": round(total_water, 1),
            "daysSinceWatering": days_since_watering
        },
        "currentConditions": current_conditions
    }


@router.get("/summary")
async def get_summary(db: Session = Depends(get_db)):
    """
    Get summary statistics for the farm
    """
    # Total irrigations
    total_irrigations = db.query(func.count(IrrigationEvent.id))\
        .filter(IrrigationEvent.status == "completed")\
        .scalar() or 0
    
    # Total water used (all time)
    total_water = db.query(func.sum(IrrigationEvent.actual_volume_liters))\
        .filter(IrrigationEvent.status == "completed")\
        .scalar() or 0
    
    # Average irrigation duration
    avg_duration = db.query(func.avg(IrrigationEvent.actual_duration_min))\
        .filter(IrrigationEvent.status == "completed")\
        .scalar() or 0
    
    # Sensor readings count
    sensor_count = db.query(func.count(SensorReading.id)).scalar() or 0
    
    # Latest sensor data age
    latest = db.query(SensorReading)\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    data_age_minutes = 0
    if latest:
        data_age_minutes = int((datetime.utcnow() - latest.timestamp).total_seconds() / 60)
    
    return {
        "total_irrigations": total_irrigations,
        "total_water_liters": round(total_water, 1),
        "avg_duration_minutes": round(avg_duration, 1),
        "sensor_readings": sensor_count,
        "last_data_age_minutes": data_age_minutes,
        "system_health": "healthy" if data_age_minutes < 10 else "warning"
    }
