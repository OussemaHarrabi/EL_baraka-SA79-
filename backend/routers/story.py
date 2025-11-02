"""
Story API Router - Tunisian Dialect Storytelling
Mabrouka's button-driven interface
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from database import get_db
from models import SensorReading, IrrigationEvent, UserPreference
from services.story_generator import story_generator
from services.weather_service import weather_service
from utils.image_helper import get_icon_with_fallback, get_emoji_fallback

router = APIRouter()


@router.get("/soil-status")
async def get_soil_status_story(
    db: Session = Depends(get_db)
):
    """
    Button: 🌱 شنوة حال التربة؟ (How's the soil?)
    
    Returns story about current soil condition
    """
    # Get latest sensor reading
    latest = db.query(SensorReading)\
        .filter(SensorReading.node_id == "soil_1")\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    if not latest:
        return {
            "story": {
                "title": "حالة التربة",
                "main_text": "ما فماش معلومات من الحساسات دلوقتي. تحقق من الحساس.",
                "tone": "warning"
            }
        }
    
    # Get last irrigation
    last_irrigation = db.query(IrrigationEvent)\
        .filter(IrrigationEvent.status == "completed")\
        .order_by(IrrigationEvent.end_time.desc())\
        .first()
    
    last_watered = last_irrigation.end_time if last_irrigation else None
    
    # Get weather forecast
    try:
        weather_data = await weather_service.get_current_weather()
        forecast_data = await weather_service.get_forecast(days=1)
        forecast = {
            "rain_probability": forecast_data.get("tomorrow", {}).get("rainProbability", 0),
            "temperature": weather_data.get("temp", latest.temperature_celsius)
        }
    except Exception as e:
        forecast = None
    
    # Generate story
    story = story_generator.generate_soil_status_story(
        moisture=latest.moisture_percent,
        temperature=latest.temperature_celsius,
        last_watered=last_watered,
        weather_forecast=forecast
    )
    
    return story


@router.get("/irrigation-needed")
async def get_irrigation_needed_story(
    crop: str = "tomatoes",
    db: Session = Depends(get_db)
):
    """
    Button: 💧 لازم نسقي دلوقتي؟ (Do I need to water now?)
    
    Returns yes/no answer with reasoning
    """
    # Get latest sensor reading
    latest = db.query(SensorReading)\
        .filter(SensorReading.node_id == "soil_1")\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    if not latest:
        return {
            "story": {
                "title": "لازم نسقي؟",
                "main_text": "ما نجموش نحددو دلوقتي، الحساس ما يخدمش.",
                "tone": "warning"
            }
        }
    
    # Get user preferences for optimal range
    pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    
    # Get crop optimal range (simplified)
    optimal_ranges = {
        "tomatoes": (50, 70),
        "onions": (45, 65),
        "mint": (60, 80)
    }
    optimal_min, optimal_max = optimal_ranges.get(crop, (50, 70))
    
    # Generate story
    story = story_generator.generate_irrigation_needed_story(
        moisture=latest.moisture_percent,
        optimal_min=optimal_min,
        temperature=latest.temperature_celsius,
        crop_type=crop
    )
    
    return story


@router.get("/weather")
async def get_weather_story(
    db: Session = Depends(get_db)
):
    """
    Button: ☀️ شنوة حال الجو؟ (What's the weather?)
    
    Returns weather in simple Tunisian
    """
    try:
        weather = await weather_service.get_current_weather()
        forecast_data = await weather_service.get_forecast(days=2)
        
        temp = weather.get("temp", 25)
        description = weather.get("description", "")
        
        # Build story
        if temp > 35:
            temp_desc = "حر جهنّم"
            advice = "ما تسقيش في الشمس، استنّى للعشية"
        elif temp > 30:
            temp_desc = "سخون برشة"
            advice = "سقّي الصباح الباكر أو العشية"
        elif temp > 25:
            temp_desc = "جو مليح"
            advice = "وقت مضبوط للسقي"
        else:
            temp_desc = "برودة شوية"
            advice = "الماء ما يتبخّرش برشة"
        
        story = f"الجو اليوم {temp_desc}، {temp:.0f} درجة. {advice}."
        
        # Check for rain
        tomorrow = forecast_data.get("tomorrow", {})
        rain_prob = tomorrow.get("rainProbability", 0)
        if rain_prob > 60:
            story += " باش تشتي قريب، ما تسقيش برشة."
        elif rain_prob > 30:
            story += " ممكن تشتي شوية."
        
        # Get weather icon based on temperature
        weather_icon = get_icon_with_fallback(
            "sun_strong" if temp > 30 else "sun_mild",
            format="png",  # Use PNG instead of SVG
            size="large"
        )
        
        # Add emoji fallback
        weather_icon["emoji"] = get_emoji_fallback("sun_strong" if temp > 30 else "sun_mild")
        
        # Rain icon if needed
        context_icons = []
        if rain_prob > 50:
            rain_icon = get_icon_with_fallback("cloud_rain", format="png", size="medium")
            rain_icon["emoji"] = get_emoji_fallback("cloud_rain")
            context_icons.append(rain_icon)
        
        return {
            "story": {
                "title": "حالة الجو",
                "main_text": story,
                "subtitle": f"الحرارة: {temp:.0f}°",
                "tone": "neutral"
            },
            "icons": {
                "primary": weather_icon,
                "context": context_icons
            },
            "forecast": {
                "today": {"temp": temp, "description_tn": temp_desc},
                "tomorrow": tomorrow
            }
        }
    except Exception as e:
        return {
            "story": {
                "title": "حالة الجو",
                "main_text": "ما نجموش نجيبو معلومات الجو دلوقتي.",
                "tone": "warning"
            }
        }


@router.get("/pump-status")
async def get_pump_status_story(
    db: Session = Depends(get_db)
):
    """
    Button: 🚿 الموتور يخدم؟ (Is the pump working?)
    
    Returns pump status story
    """
    # Check for active irrigation
    active = db.query(IrrigationEvent)\
        .filter(IrrigationEvent.status == "active")\
        .first()
    
    if active:
        elapsed = (datetime.utcnow() - active.start_time).total_seconds() / 60
        remaining = active.planned_duration_min - elapsed
        story = f"الموتور يخدم دلوقتي! 🚿 بدا السقي من {active.start_time.strftime('%H:%M')}."
        tone = "active"
        pump_icon_key = "pump_working"
        animation = "spin"
    else:
        # Check last irrigation
        last = db.query(IrrigationEvent)\
            .filter(IrrigationEvent.status == "completed")\
            .order_by(IrrigationEvent.end_time.desc())\
            .first()
        
        if last and last.end_time:
            hours_ago = (datetime.utcnow() - last.end_time).total_seconds() / 3600
            if hours_ago < 1:
                story = f"الموتور وقف توّا. آخر سقي كان {int(hours_ago * 60)} دقيقة."
            elif hours_ago < 24:
                story = f"الموتور واقف. آخر سقي كان {int(hours_ago)} ساعة."
            else:
                story = f"الموتور واقف. آخر سقي كان {int(hours_ago / 24)} يوم."
        else:
            story = "الموتور واقف. ما فماش سقي اليوم."
        
        tone = "idle"
        pump_icon_key = "pump_idle"
        animation = None
    
    # Get pump icon with flexible format
    pump_icon = get_icon_with_fallback(
        pump_icon_key,
        format="png",
        size="large",
        animation=animation
    )
    pump_icon["emoji"] = get_emoji_fallback(pump_icon_key)
    
    return {
        "story": {
            "title": "حالة الموتور",
            "main_text": story,
            "tone": tone
        },
        "icons": {
            "primary": pump_icon
        },
        "actions": [
            {
                "id": "stop_pump",
                "label": "وقّف الموتور",
                "icon": "⏹️",
                "style": "primary",
                "color": "red",
                "endpoint": f"/api/irrigation/stop/{active.id}"
            } if active else {
                "id": "start_irrigation",
                "label": "شغّل الموتور",
                "icon": "▶️",
                "style": "primary",
                "color": "green",
                "endpoint": "/api/irrigation/start"
            }
        ]
    }


@router.get("/savings")
async def get_savings_story(
    period: str = "week",
    db: Session = Depends(get_db)
):
    """
    Button: 💰 قداش وفّرنا؟ (How much did we save?)
    
    Returns savings story with comparisons
    """
    # Determine time period
    if period == "day":
        since = datetime.utcnow() - timedelta(days=1)
    elif period == "week":
        since = datetime.utcnow() - timedelta(days=7)
    elif period == "month":
        since = datetime.utcnow() - timedelta(days=30)
    else:
        since = datetime.utcnow() - timedelta(days=7)
    
    # Get irrigation data
    events = db.query(IrrigationEvent)\
        .filter(
            IrrigationEvent.start_time >= since,
            IrrigationEvent.status == "completed"
        )\
        .all()
    
    total_liters = sum(e.actual_volume_liters or 0 for e in events)
    
    # Estimate manual irrigation (40% more)
    manual_estimate = total_liters * 1.4
    
    # Calculate cost (4 millimes per liter)
    cost_tnd = total_liters * 0.004
    manual_cost = manual_estimate * 0.004
    savings_tnd = manual_cost - cost_tnd
    
    # Generate story
    story = story_generator.generate_savings_story(
        total_liters=total_liters,
        manual_estimate=manual_estimate,
        cost_tnd=cost_tnd,
        savings_tnd=savings_tnd,
        period=period
    )
    
    return story


@router.get("/last-week")
async def get_weekly_summary_story(
    db: Session = Depends(get_db)
):
    """
    Button: 📊 شنوة صار الجمعة؟ (What happened last week?)
    
    Returns weekly summary story
    """
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    # Get irrigations
    irrigations = db.query(IrrigationEvent)\
        .filter(
            IrrigationEvent.start_time >= week_ago,
            IrrigationEvent.status == "completed"
        )\
        .order_by(IrrigationEvent.start_time.asc())\
        .all()
    
    total_water = sum(e.actual_volume_liters or 0 for e in irrigations)
    
    # Format for story generator
    irr_list = [
        {
            "date": e.start_time,
            "water_liters": e.actual_volume_liters,
            "reason": e.decision_reason or "سقي عادي"
        }
        for e in irrigations
    ]
    
    # Mock weather events (would come from weather cache in production)
    weather_events = []
    
    # Generate story
    story = story_generator.generate_weekly_summary_story(
        irrigations=irr_list,
        total_water=total_water,
        weather_events=weather_events
    )
    
    return story


@router.get("/crop-progress")
async def get_crop_progress_story(
    crop: str = "tomatoes",
    db: Session = Depends(get_db)
):
    """
    Button: 🌾 الطماطم تكبر مليح؟ (Are tomatoes growing well?)
    
    Returns crop progress story
    """
    from models import Crop
    
    # Get crop data
    crop_data = db.query(Crop)\
        .filter(Crop.user_id == current_user.id, Crop.name.ilike(f"%{crop}%"))\
        .first()
    
    if not crop_data:
        return {
            "story": {
                "title": "حالة الزرع",
                "main_text": f"ما عندناش معلومات على {crop} دلوقتي.",
                "tone": "neutral"
            }
        }
    
    days_since_planting = (datetime.utcnow() - crop_data.planted_date).days
    
    # Estimate growth (simplified)
    expected_growth_cm = days_since_planting * 0.5  # Rough estimate
    
    crop_tn = story_generator._crop_to_tunisian(crop)
    
    if crop_data.health_status == "good":
        story = f"{crop_tn} يكبرو مليح! من {days_since_planting} يوم زرعناهم. الحالة ممتازة."
        tone = "happy"
    elif crop_data.health_status == "attention":
        story = f"{crop_tn} يحتاجو اهتمام شوية. من {days_since_planting} يوم زرعناهم."
        tone = "concerned"
    else:
        story = f"{crop_tn} في حالة عادية. من {days_since_planting} يوم زرعناهم."
        tone = "neutral"
    
    return {
        "story": {
            "title": "حالة الزرع",
            "main_text": story,
            "subtitle": f"{days_since_planting} يوم من الزراعة",
            "tone": tone
        },
        "icons": {
            "primary": {
                "name": "crop_growing",
                "file": "plant_growing.svg",
                "size": "large"
            },
            "emotion": {
                "name": "emotion",
                "file": "face_happy.svg" if crop_data.health_status == "good" else "face_neutral.svg"
            }
        },
        "progress": {
            "days_since_planting": days_since_planting,
            "growth_stage": crop_data.growth_stage,
            "health_status": crop_data.health_status
        }
    }


@router.get("/alerts")
async def get_alerts_story(
    db: Session = Depends(get_db)
):
    """
    Button: ⚠️ في مشكلة؟ (Is there a problem?)
    
    Returns active alerts story
    """
    from models import Alert
    
    # Get active alerts
    alerts = db.query(Alert)\
        .filter(Alert.resolved == False)\
        .order_by(Alert.severity.desc(), Alert.timestamp.desc())\
        .all()
    
    if not alerts:
        return {
            "story": {
                "title": "التنبيهات",
                "main_text": "الحمد لله، ما فماش مشاكل. كل شيء يخدم مليح!",
                "tone": "happy"
            },
            "icons": {
                "primary": {"name": "all_good", "file": "checkmark_large.svg", "size": "large"},
                "emotion": {"name": "happy", "file": "face_happy.svg"}
            }
        }
    
    # Build story
    if len(alerts) == 1:
        alert = alerts[0]
        story = f"فما مشكل واحد: {alert.message}."
    else:
        story = f"فما {len(alerts)} مشاكل تحتاج اهتمام."
    
    # List alerts in Tunisian
    alert_list = []
    for alert in alerts[:3]:  # Show max 3
        severity_tn = {"critical": "خطير", "warning": "تحذير", "info": "معلومة"}.get(alert.severity, "")
        alert_list.append({
            "severity": severity_tn,
            "message": alert.message,
            "message_tn": translate_alert_to_tunisian(alert.alert_type),
            "timestamp": alert.timestamp.isoformat()
        })
    
    return {
        "story": {
            "title": "التنبيهات",
            "main_text": story,
            "tone": "warning" if any(a.severity == "critical" for a in alerts) else "concerned"
        },
        "alerts": alert_list,
        "icons": {
            "primary": {"name": "alert", "file": "alert.svg", "size": "large"},
            "emotion": {"name": "concerned", "file": "face_concerned.svg"}
        }
    }


def translate_alert_to_tunisian(alert_type: str) -> str:
    """Translate alert types to Tunisian"""
    translations = {
        "sensor_offline": "الحساس ما يخدمش",
        "low_moisture": "التربة ناشفة برشة",
        "pump_error": "المضخة فيها مشكل",
        "high_temperature": "الجو سخون برشة",
        "low_battery": "البطارية ضعيفة"
    }
    return translations.get(alert_type, alert_type)
