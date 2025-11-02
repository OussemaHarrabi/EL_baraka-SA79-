from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional

from database import get_db
from models import Crop, IrrigationEvent, SensorReading

router = APIRouter()

@router.get("")
async def get_crops(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get all crops for user
    """
    crops = db.query(Crop).filter(Crop.user_id == user_id).all()
    
    return [
        {
            "id": c.id,
            "name": c.name,
            "name_ar": c.name_ar,
            "name_tn": c.name_tn or get_tunisian_name(c.name),
            "variety": c.variety,
            "planted_date": c.planted_date.isoformat(),
            "area_m2": c.area_m2,
            "growth_stage": c.growth_stage,
            "health_status": c.health_status,
            "assigned_sensors": c.assigned_sensors or [],
            "expected_harvest": c.expected_harvest_date.isoformat() if c.expected_harvest_date else None,
            "days_since_planting": (datetime.utcnow() - c.planted_date).days
        }
        for c in crops
    ]


@router.post("")
async def create_crop(
    crop_data: dict,
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Create new crop entry
    
    Example: {
        "name": "Onions",
        "planted_date": "2025-11-01",
        "area_m2": 100,
        "variety": "Red Onion"
    }
    """
    # Parse planted date
    planted_date = datetime.fromisoformat(crop_data["planted_date"].replace("Z", "+00:00"))
    
    crop = Crop(
        user_id=user_id,
        name=crop_data["name"],
        name_tn=get_tunisian_name(crop_data["name"]),
        variety=crop_data.get("variety"),
        planted_date=planted_date,
        area_m2=crop_data["area_m2"],
        growth_stage="initial",
        health_status="good",
        assigned_sensors=crop_data.get("assigned_sensors", ["soil_1"]),
        notes=crop_data.get("notes")
    )
    
    # Calculate expected harvest (rough estimate)
    harvest_days = get_harvest_days(crop_data["name"])
    crop.expected_harvest_date = planted_date + timedelta(days=harvest_days)
    
    db.add(crop)
    db.commit()
    db.refresh(crop)
    
    return {
        "status": "success",
        "message": f"Crop '{crop.name}' added successfully",
        "crop_id": crop.id,
        "expected_harvest": crop.expected_harvest_date.isoformat()
    }


@router.get("/{crop_id}")
async def get_crop_details(
    crop_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific crop
    """
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    # Get latest sensor reading for this crop
    latest_reading = None
    if crop.assigned_sensors:
        latest_reading = db.query(SensorReading)\
            .filter(SensorReading.node_id.in_(crop.assigned_sensors))\
            .order_by(SensorReading.timestamp.desc())\
            .first()
    
    # Get irrigation count for this crop
    irrigation_count = db.query(IrrigationEvent)\
        .filter(
            IrrigationEvent.start_time >= crop.planted_date,
            IrrigationEvent.status == "completed"
        )\
        .count()
    
    return {
        "id": crop.id,
        "name": crop.name,
        "name_tn": crop.name_tn or get_tunisian_name(crop.name),
        "variety": crop.variety,
        "planted_date": crop.planted_date.isoformat(),
        "expected_harvest": crop.expected_harvest_date.isoformat() if crop.expected_harvest_date else None,
        "area_m2": crop.area_m2,
        "growth_stage": crop.growth_stage,
        "health_status": crop.health_status,
        "assigned_sensors": crop.assigned_sensors or [],
        "notes": crop.notes,
        "days_since_planting": (datetime.utcnow() - crop.planted_date).days,
        "irrigation_count": irrigation_count,
        "current_moisture": latest_reading.moisture_percent if latest_reading else None,
        "current_temperature": latest_reading.temperature_celsius if latest_reading else None
    }


@router.put("/{crop_id}")
async def update_crop(
    crop_id: int,
    updates: dict,
    db: Session = Depends(get_db)
):
    """
    Update crop information
    
    Example: {"health_status": "attention", "notes": "Leaves turning yellow"}
    """
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    # Update allowed fields
    allowed_fields = [
        "variety", "growth_stage", "health_status", "assigned_sensors",
        "notes", "expected_harvest_date", "area_m2"
    ]
    
    for field, value in updates.items():
        if field in allowed_fields and hasattr(crop, field):
            setattr(crop, field, value)
    
    crop.updated_at = datetime.utcnow()
    db.commit()
    
    return {
        "status": "success",
        "message": "Crop updated",
        "crop_id": crop.id
    }


@router.delete("/{crop_id}")
async def delete_crop(
    crop_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete crop (e.g., after harvest)
    """
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    db.delete(crop)
    db.commit()
    
    return {
        "status": "success",
        "message": f"Crop '{crop.name}' deleted"
    }


@router.get("/{crop_id}/irrigation-history")
async def get_crop_irrigation_history(
    crop_id: int,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """
    Get irrigation history for a specific crop
    """
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    since = datetime.utcnow() - timedelta(days=days)
    
    events = db.query(IrrigationEvent)\
        .filter(
            IrrigationEvent.start_time >= max(since, crop.planted_date),
            IrrigationEvent.status == "completed"
        )\
        .order_by(IrrigationEvent.start_time.desc())\
        .all()
    
    total_water = sum(e.actual_volume_liters or 0 for e in events)
    
    return {
        "crop_name": crop.name,
        "period_days": days,
        "total_irrigations": len(events),
        "total_water_liters": round(total_water, 1),
        "avg_water_per_irrigation": round(total_water / len(events), 1) if events else 0,
        "events": [
            {
                "date": e.start_time.isoformat(),
                "duration_min": e.actual_duration_min,
                "water_liters": e.actual_volume_liters,
                "trigger": e.trigger_type
            }
            for e in events
        ]
    }


@router.get("/{crop_id}/recommendations")
async def get_crop_recommendations(
    crop_id: int,
    db: Session = Depends(get_db)
):
    """
    Get AI recommendations specific to this crop
    """
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    # Get latest sensor data
    latest_reading = None
    if crop.assigned_sensors:
        latest_reading = db.query(SensorReading)\
            .filter(SensorReading.node_id.in_(crop.assigned_sensors))\
            .order_by(SensorReading.timestamp.desc())\
            .first()
    
    # Generate recommendations based on crop type and current conditions
    recommendations = generate_crop_recommendations(crop, latest_reading)
    
    return recommendations


def get_tunisian_name(crop_name: str) -> str:
    """
    Get Tunisian dialect name for crop
    """
    names = {
        "Tomatoes": "طماطم",
        "Onions": "بصل",
        "Mint": "نعناع",
        "Peppers": "فلفل",
        "Lettuce": "خس"
    }
    return names.get(crop_name, crop_name)


def get_harvest_days(crop_name: str) -> int:
    """
    Get typical days to harvest for crop
    """
    days = {
        "Tomatoes": 90,
        "Onions": 120,
        "Mint": 60,
        "Peppers": 75,
        "Lettuce": 45
    }
    return days.get(crop_name, 90)


def generate_crop_recommendations(crop: Crop, latest_reading: Optional[SensorReading]) -> dict:
    """
    Generate crop-specific recommendations
    """
    recommendations = {
        "watering": "Water every 2-3 days based on soil moisture",
        "watering_tn": "اسقي كل يومين أو ثلاثة حسب رطوبة التربة",
        "next_watering": None,
        "fertilization": None,
        "pest_control": None,
        "general_care": []
    }
    
    # Moisture-based watering recommendation
    if latest_reading and latest_reading.moisture_percent:
        if latest_reading.moisture_percent < 45:
            recommendations["watering"] = "Water soon - soil is getting dry"
            recommendations["watering_tn"] = "اسقي قريب - التربة بدات تنشف"
            recommendations["next_watering"] = "Within 24 hours"
        elif latest_reading.moisture_percent > 70:
            recommendations["watering"] = "No watering needed - soil is moist"
            recommendations["watering_tn"] = "ما تحتاجش سقي - التربة رطبة"
            recommendations["next_watering"] = "In 3-4 days"
    
    # Growth stage recommendations
    if crop.growth_stage == "initial":
        recommendations["general_care"].append("Keep soil consistently moist during germination")
        recommendations["fertilization"] = "Light nitrogen fertilizer after 2 weeks"
    elif crop.growth_stage == "mid":
        recommendations["fertilization"] = "Balanced NPK fertilizer every 2 weeks"
        recommendations["pest_control"] = "Monitor for common pests weekly"
    elif crop.growth_stage == "late":
        recommendations["watering"] = "Reduce watering frequency as harvest approaches"
        recommendations["general_care"].append("Prepare for harvest in coming weeks")
    
    return recommendations
