from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from models import UserPreference, IrrigationSchedule

router = APIRouter()

@router.get("")
async def get_preferences(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get user preferences and settings
    """
    pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
    
    if not pref:
        raise HTTPException(status_code=404, detail="User preferences not found")
    
    return {
        "auto_irrigation_enabled": pref.auto_irrigation_enabled,
        "require_approval": pref.require_approval,
        "notification_methods": [pref.notification_method] if pref.notification_method else ["app"],
        "notify_on_irrigation": pref.notify_on_irrigation,
        "notify_on_alert": pref.notify_on_alert,
        "phone_number": pref.phone_number,
        "language": "tn",  # Tunisian dialect
        "max_daily_water_liters": pref.max_daily_water_liters,
        "min_pump_interval_minutes": pref.min_pump_interval_minutes,
        "field_name": pref.field_name,
        "crop_type": pref.crop_type,
        "field_size_hectares": pref.field_size_hectares,
        "location": pref.location
    }


@router.put("")
async def update_preferences(
    updates: dict,
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Update user preferences
    
    Example: {"auto_irrigation_enabled": true, "require_approval": false}
    """
    pref = db.query(UserPreference).filter(UserPreference.user_id == user_id).first()
    
    if not pref:
        raise HTTPException(status_code=404, detail="User preferences not found")
    
    # Update allowed fields
    allowed_fields = [
        "auto_irrigation_enabled", "require_approval", "notify_on_irrigation",
        "notify_on_alert", "notification_method", "phone_number",
        "max_daily_water_liters", "min_pump_interval_minutes",
        "field_name", "crop_type", "field_size_hectares", "location"
    ]
    
    for field, value in updates.items():
        if field in allowed_fields and hasattr(pref, field):
            setattr(pref, field, value)
    
    db.commit()
    db.refresh(pref)
    
    return {
        "status": "success",
        "message": "Preferences updated",
        "updated_fields": list(updates.keys())
    }


@router.get("/irrigation-schedule")
async def get_irrigation_schedule(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get irrigation schedule preferences
    """
    schedule = db.query(IrrigationSchedule)\
        .filter(IrrigationSchedule.user_id == user_id)\
        .first()
    
    if not schedule:
        # Return default schedule
        return {
            "enabled": True,
            "preferred_times": ["06:00", "18:00"],
            "avoid_times": ["12:00-15:00"],
            "max_duration_minutes": 30,
            "active_days": [0, 1, 2, 3, 4, 5, 6],
            "min_moisture_trigger": 45.0
        }
    
    return {
        "enabled": schedule.enabled,
        "preferred_times": schedule.preferred_times,
        "avoid_times": schedule.avoid_times,
        "max_duration_minutes": schedule.max_duration_minutes,
        "active_days": schedule.active_days,
        "min_moisture_trigger": schedule.min_moisture_trigger,
        "max_temperature_trigger": schedule.max_temperature_trigger
    }


@router.put("/irrigation-schedule")
async def update_irrigation_schedule(
    updates: dict,
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Update irrigation schedule preferences
    
    Example: {"preferred_times": ["05:30", "19:00"], "max_duration_minutes": 25}
    """
    schedule = db.query(IrrigationSchedule)\
        .filter(IrrigationSchedule.user_id == user_id)\
        .first()
    
    if not schedule:
        # Create new schedule
        schedule = IrrigationSchedule(
            user_id=user_id,
            preferred_times=updates.get("preferred_times", ["06:00", "18:00"]),
            avoid_times=updates.get("avoid_times"),
            max_duration_minutes=updates.get("max_duration_minutes", 30),
            active_days=updates.get("active_days", [0, 1, 2, 3, 4, 5, 6]),
            min_moisture_trigger=updates.get("min_moisture_trigger"),
            max_temperature_trigger=updates.get("max_temperature_trigger")
        )
        db.add(schedule)
    else:
        # Update existing
        for field, value in updates.items():
            if hasattr(schedule, field):
                setattr(schedule, field, value)
    
    db.commit()
    
    return {
        "status": "success",
        "message": "Irrigation schedule updated"
    }


@router.get("/quiet-hours")
async def get_quiet_hours(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get quiet hours when notifications should be silenced
    """
    return {
        "enabled": True,
        "start": "22:00",
        "end": "06:00",
        "allow_urgent": True  # Allow urgent alerts even during quiet hours
    }


@router.put("/quiet-hours")
async def update_quiet_hours(
    updates: dict,
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Update quiet hours settings
    """
    # This would be stored in UserPreference or separate table
    # For now, just acknowledge the update
    return {
        "status": "success",
        "message": "Quiet hours updated",
        "settings": updates
    }
