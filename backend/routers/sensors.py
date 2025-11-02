from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

from database import get_db
from models import SensorReading
from schemas import SensorReadingCreate, SensorReadingResponse

router = APIRouter()

@router.post("/ingest", status_code=201)
async def ingest_sensor_data(
    data: SensorReadingCreate,
    db: Session = Depends(get_db)
):
    """
    Ingest sensor data from MQTT or direct HTTP
    
    This endpoint receives sensor readings and stores them in the database
    """
    try:
        # Create sensor reading
        reading = SensorReading(
            node_id=data.node_id,
            moisture_percent=data.moisture_percent,
            temperature_celsius=data.temperature_celsius,
            salinity_ec=data.salinity_ec,
            light_lux=data.light_lux,
            flow_rate_lpm=data.flow_rate_lpm,
            total_volume_liters=data.total_volume_liters,
            battery_voltage=data.battery_voltage,
            signal_strength_dbm=data.signal_strength_dbm
        )
        
        db.add(reading)
        db.commit()
        db.refresh(reading)
        
        return {
            "status": "success",
            "message": "Sensor data ingested",
            "reading_id": reading.id,
            "timestamp": reading.timestamp.isoformat()
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to ingest data: {str(e)}")


@router.get("/latest/{node_id}", response_model=SensorReadingResponse)
async def get_latest_reading(
    node_id: str,
    db: Session = Depends(get_db)
):
    """
    Get latest sensor reading for a specific node
    """
    reading = db.query(SensorReading)\
        .filter(SensorReading.node_id == node_id)\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    if not reading:
        raise HTTPException(status_code=404, detail=f"No data found for node {node_id}")
    
    return reading


@router.get("/history/{node_id}")
async def get_sensor_history(
    node_id: str,
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """
    Get historical sensor readings
    
    Args:
        node_id: Sensor node identifier
        hours: Number of hours of history to retrieve (default: 24)
    """
    since = datetime.utcnow() - timedelta(hours=hours)
    
    readings = db.query(SensorReading)\
        .filter(
            SensorReading.node_id == node_id,
            SensorReading.timestamp >= since
        )\
        .order_by(SensorReading.timestamp.asc())\
        .all()
    
    # Format for charts
    history = [
        {
            "timestamp": r.timestamp.isoformat(),
            "value": r.moisture_percent,
            "temperature": r.temperature_celsius
        }
        for r in readings
    ]
    
    return {
        "node_id": node_id,
        "period_hours": hours,
        "data_points": len(history),
        "history": history
    }


@router.get("/stats/{node_id}")
async def get_sensor_stats(
    node_id: str,
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """
    Get statistical summary of sensor data
    """
    from sqlalchemy import func
    
    since = datetime.utcnow() - timedelta(hours=hours)
    
    stats = db.query(
        func.avg(SensorReading.moisture_percent).label("avg_moisture"),
        func.min(SensorReading.moisture_percent).label("min_moisture"),
        func.max(SensorReading.moisture_percent).label("max_moisture"),
        func.avg(SensorReading.temperature_celsius).label("avg_temp"),
        func.count(SensorReading.id).label("reading_count")
    ).filter(
        SensorReading.node_id == node_id,
        SensorReading.timestamp >= since
    ).first()
    
    if not stats or stats.reading_count == 0:
        raise HTTPException(status_code=404, detail="No data available for statistics")
    
    return {
        "node_id": node_id,
        "period_hours": hours,
        "avg_moisture": round(stats.avg_moisture, 2) if stats.avg_moisture else None,
        "min_moisture": round(stats.min_moisture, 2) if stats.min_moisture else None,
        "max_moisture": round(stats.max_moisture, 2) if stats.max_moisture else None,
        "avg_temperature": round(stats.avg_temp, 2) if stats.avg_temp else None,
        "reading_count": stats.reading_count
    }


@router.delete("/cleanup")
async def cleanup_old_data(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Delete sensor data older than specified days
    
    Args:
        days: Keep data newer than this many days (default: 30)
    """
    cutoff = datetime.utcnow() - timedelta(days=days)
    
    deleted = db.query(SensorReading)\
        .filter(SensorReading.timestamp < cutoff)\
        .delete()
    
    db.commit()
    
    return {
        "status": "success",
        "deleted_records": deleted,
        "cutoff_date": cutoff.isoformat()
    }
