from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from database import get_db
from models import SensorReading, IrrigationEvent, Insight, Alert

router = APIRouter()

@router.get("/today")
async def get_today_insights(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get daily summary and actionable insights
    "What should I do today?"
    """
    # Get latest sensor reading
    latest = db.query(SensorReading)\
        .filter(SensorReading.node_id == "soil_1")\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    # Get today's irrigation
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_irrigations = db.query(IrrigationEvent)\
        .filter(
            IrrigationEvent.start_time >= today_start,
            IrrigationEvent.status.in_(["completed", "active"])
        )\
        .count()
    
    # Get active alerts
    active_alerts = db.query(Alert)\
        .filter(Alert.resolved == False)\
        .count()
    
    # Generate summary
    if latest:
        moisture = latest.moisture_percent
        if moisture < 45:
            status = "needs attention"
            status_tn = "يحتاج اهتمام"
            summary = f"Your tomatoes need water. Soil moisture at {moisture:.0f}%."
            summary_tn = f"الطماطم تحتاج ماء. رطوبة التربة {moisture:.0f}%."
        elif moisture > 70:
            status = "excellent"
            status_tn = "ممتاز"
            summary = f"Your tomatoes are well watered. Soil moisture at {moisture:.0f}%."
            summary_tn = f"الطماطم مسقية مليح. رطوبة التربة {moisture:.0f}%."
        else:
            status = "good"
            status_tn = "مليح"
            summary = f"Your tomatoes are healthy. Soil moisture at {moisture:.0f}%."
            summary_tn = f"الطماطم مليحة. رطوبة التربة {moisture:.0f}%."
    else:
        status = "unknown"
        status_tn = "غير معروف"
        summary = "No sensor data available."
        summary_tn = "ما فماش معلومات من الحساسات."
    
    # Actions needed
    actions_needed = []
    
    if latest and latest.moisture_percent < 45:
        actions_needed.append({
            "priority": "high",
            "title": "Water your crops",
            "title_tn": "اسقي المزروعات",
            "reason": f"Soil moisture at {latest.moisture_percent:.0f}%, below optimal",
            "reason_tn": f"رطوبة التربة {latest.moisture_percent:.0f}%، أقل من المطلوب",
            "action_url": "/api/irrigation/start"
        })
    
    if active_alerts > 0:
        actions_needed.append({
            "priority": "medium",
            "title": f"Check {active_alerts} active alert(s)",
            "title_tn": f"شوف {active_alerts} تنبيه",
            "reason": "System alerts need attention",
            "reason_tn": "فما تنبيهات تحتاج اهتمام",
            "action_url": "/api/notifications/alerts/active"
        })
    
    # Achievements
    achievements = []
    
    # Check water savings
    week_ago = datetime.utcnow() - timedelta(days=7)
    week_water = db.query(func.sum(IrrigationEvent.actual_volume_liters))\
        .filter(
            IrrigationEvent.start_time >= week_ago,
            IrrigationEvent.status == "completed"
        )\
        .scalar() or 0
    
    if week_water > 0:
        manual_estimate = week_water * 1.4  # Assume 40% more with manual
        savings = manual_estimate - week_water
        achievements.append(f"Saved {savings:.0f}L water this week vs manual irrigation")
        achievements.append(f"وفرت {savings:.0f} لتر ماء هالأسبوع")
    
    return {
        "status": status,
        "status_tn": status_tn,
        "summary": summary,
        "summary_tn": summary_tn,
        "current_moisture": latest.moisture_percent if latest else None,
        "irrigations_today": today_irrigations,
        "active_alerts": active_alerts,
        "actions_needed": actions_needed,
        "achievements": achievements,
        "weather_note": "Check weather forecast for rain predictions",
        "weather_note_tn": "شوف توقعات الجو للأمطار"
    }


@router.get("/weekly-report")
async def get_weekly_report(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Generate weekly summary report
    """
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    # Irrigation stats
    irrigations = db.query(IrrigationEvent)\
        .filter(
            IrrigationEvent.start_time >= week_ago,
            IrrigationEvent.status == "completed"
        )\
        .all()
    
    total_water = sum(e.actual_volume_liters or 0 for e in irrigations)
    total_duration = sum(e.actual_duration_min or 0 for e in irrigations)
    
    # Moisture stats
    avg_moisture = db.query(func.avg(SensorReading.moisture_percent))\
        .filter(
            SensorReading.node_id == "soil_1",
            SensorReading.timestamp >= week_ago
        )\
        .scalar() or 0
    
    # Alerts count
    alerts_count = db.query(Alert)\
        .filter(Alert.timestamp >= week_ago)\
        .count()
    
    return {
        "period": "Last 7 days",
        "period_tn": "آخر 7 أيام",
        "summary": {
            "total_irrigations": len(irrigations),
            "total_water_liters": round(total_water, 1),
            "total_duration_minutes": total_duration,
            "avg_moisture_percent": round(avg_moisture, 1),
            "alerts_count": alerts_count
        },
        "highlights": [
            f"Completed {len(irrigations)} irrigation sessions",
            f"Used {total_water:.0f}L of water",
            f"Average soil moisture: {avg_moisture:.0f}%"
        ],
        "highlights_tn": [
            f"أكملت {len(irrigations)} عملية سقي",
            f"استعملت {total_water:.0f} لتر ماء",
            f"معدل رطوبة التربة: {avg_moisture:.0f}%"
        ],
        "recommendations": [
            "Continue current watering schedule",
            "Monitor for any pest activity",
            "Check irrigation system for leaks"
        ]
    }


@router.get("/anomalies")
async def get_anomalies(
    days: int = 7,
    db: Session = Depends(get_db)
):
    """
    Detect unusual patterns or anomalies
    "Is something weird happening?"
    """
    since = datetime.utcnow() - timedelta(days=days)
    
    anomalies = []
    
    # Check for unusual moisture drops
    readings = db.query(SensorReading)\
        .filter(
            SensorReading.node_id == "soil_1",
            SensorReading.timestamp >= since
        )\
        .order_by(SensorReading.timestamp.asc())\
        .all()
    
    if len(readings) > 10:
        # Calculate average moisture drop rate
        drops = []
        for i in range(1, len(readings)):
            time_diff = (readings[i].timestamp - readings[i-1].timestamp).total_seconds() / 3600
            if time_diff > 0:
                moisture_diff = readings[i-1].moisture_percent - readings[i].moisture_percent
                drop_rate = moisture_diff / time_diff
                drops.append(drop_rate)
        
        if drops:
            avg_drop = sum(drops) / len(drops)
            recent_drop = drops[-1] if drops else 0
            
            if recent_drop > avg_drop * 2:
                anomalies.append({
                    "type": "unusual_moisture_drop",
                    "severity": "warning",
                    "description": "Soil dried faster than expected",
                    "description_tn": "التربة نشفت أسرع من العادة",
                    "possible_causes": [
                        "Leak in drip line",
                        "Very hot day",
                        "Increased plant water uptake"
                    ],
                    "possible_causes_tn": [
                        "تسريب في أنبوب الري",
                        "يوم سخون برشة",
                        "النباتات تشرب ماء أكثر"
                    ],
                    "recommendation": "Check irrigation pipes for leaks",
                    "recommendation_tn": "تحقق من أنابيب الري"
                })
    
    # Check for sensor issues
    latest = db.query(SensorReading)\
        .filter(SensorReading.node_id == "soil_1")\
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    if latest:
        age_hours = (datetime.utcnow() - latest.timestamp).total_seconds() / 3600
        if age_hours > 2:
            anomalies.append({
                "type": "sensor_delay",
                "severity": "warning",
                "description": f"No sensor data for {age_hours:.1f} hours",
                "description_tn": f"ما فماش بيانات من الحساس من {age_hours:.1f} ساعة",
                "possible_causes": [
                    "Sensor offline",
                    "Battery low",
                    "Connection issue"
                ],
                "recommendation": "Check sensor status and battery",
                "recommendation_tn": "تحقق من الحساس والبطارية"
            })
    
    return {
        "period_days": days,
        "anomalies_found": len(anomalies),
        "anomalies": anomalies,
        "status": "normal" if len(anomalies) == 0 else "attention_needed"
    }


@router.get("/achievements")
async def get_achievements(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get user achievements and milestones
    """
    achievements = []
    
    # Total irrigations milestone
    total_irrigations = db.query(IrrigationEvent)\
        .filter(IrrigationEvent.status == "completed")\
        .count()
    
    if total_irrigations >= 10:
        achievements.append({
            "id": "irrigation_10",
            "title": "Irrigation Master",
            "title_tn": "خبير السقي",
            "description": f"Completed {total_irrigations} irrigation sessions",
            "icon": "🌊",
            "unlocked": True
        })
    
    # Water savings milestone
    total_water = db.query(func.sum(IrrigationEvent.actual_volume_liters))\
        .filter(IrrigationEvent.status == "completed")\
        .scalar() or 0
    
    manual_estimate = total_water * 1.4
    savings = manual_estimate - total_water
    
    if savings > 500:
        achievements.append({
            "id": "water_saver",
            "title": "Water Saver",
            "title_tn": "موفر الماء",
            "description": f"Saved {savings:.0f}L compared to manual irrigation",
            "icon": "💧",
            "unlocked": True
        })
    
    # Consistency milestone
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_irrigations = db.query(IrrigationEvent)\
        .filter(
            IrrigationEvent.start_time >= week_ago,
            IrrigationEvent.status == "completed"
        )\
        .count()
    
    if recent_irrigations >= 5:
        achievements.append({
            "id": "consistent_care",
            "title": "Consistent Caretaker",
            "title_tn": "مهتم منتظم",
            "description": "Maintained regular irrigation schedule",
            "icon": "⭐",
            "unlocked": True
        })
    
    return {
        "total_achievements": len(achievements),
        "achievements": achievements
    }
