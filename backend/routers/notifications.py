from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from database import get_db
from models import Notification, Alert

router = APIRouter()

@router.get("")
async def get_notifications(
    unread: Optional[bool] = None,
    limit: int = 20,
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get user notifications
    
    Query params:
    - unread: Filter by read status (true/false)
    - limit: Maximum number to return
    """
    query = db.query(Notification).filter(Notification.user_id == user_id)
    
    if unread is not None:
        query = query.filter(Notification.read == (not unread))
    
    notifications = query.order_by(Notification.timestamp.desc()).limit(limit).all()
    
    return [
        {
            "id": n.id,
            "type": n.type,
            "priority": n.priority,
            "title": n.title,
            "title_ar": n.title_ar,
            "title_tn": n.title_tn,
            "message": n.message,
            "message_ar": n.message_ar,
            "message_tn": n.message_tn,
            "timestamp": n.timestamp.isoformat(),
            "read": n.read,
            "action": {
                "type": n.action_type,
                "label": n.action_label,
                "endpoint": n.action_endpoint,
                "data": n.action_data
            } if n.action_type else None
        }
        for n in notifications
    ]


@router.post("/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """
    Mark notification as read
    """
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.read = True
    notification.read_at = datetime.utcnow()
    db.commit()
    
    return {"status": "success", "message": "Notification marked as read"}


@router.post("/{notification_id}/action")
async def execute_notification_action(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """
    Execute the action associated with a notification
    """
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    if not notification.action_type:
        raise HTTPException(status_code=400, detail="No action defined for this notification")
    
    # Mark as read
    notification.read = True
    notification.read_at = datetime.utcnow()
    db.commit()
    
    return {
        "status": "success",
        "action": notification.action_type,
        "endpoint": notification.action_endpoint,
        "data": notification.action_data
    }


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete/dismiss a notification
    """
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    db.delete(notification)
    db.commit()
    
    return {"status": "success", "message": "Notification deleted"}


@router.get("/unread-count")
async def get_unread_count(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get count of unread notifications
    """
    count = db.query(Notification)\
        .filter(Notification.user_id == user_id, Notification.read == False)\
        .count()
    
    return {"unread_count": count}


@router.post("/mark-all-read")
async def mark_all_read(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Mark all notifications as read
    """
    db.query(Notification)\
        .filter(Notification.user_id == user_id, Notification.read == False)\
        .update({"read": True, "read_at": datetime.utcnow()})
    
    db.commit()
    
    return {"status": "success", "message": "All notifications marked as read"}


# Alerts endpoints
@router.get("/alerts/active")
async def get_active_alerts(
    user_id: str = "mabrouka",
    db: Session = Depends(get_db)
):
    """
    Get currently active alerts (unresolved issues)
    """
    alerts = db.query(Alert)\
        .filter(Alert.resolved == False)\
        .order_by(Alert.timestamp.desc())\
        .all()
    
    return [
        {
            "id": a.id,
            "severity": a.severity,
            "type": a.alert_type,
            "message": a.message,
            "message_tn": translate_alert_to_tunisian(a.alert_type, a.message),
            "started_at": a.timestamp.isoformat()
        }
        for a in alerts
    ]


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    """
    Mark alert as resolved
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.resolved = True
    alert.resolved_at = datetime.utcnow()
    db.commit()
    
    return {"status": "success", "message": "Alert resolved"}


def translate_alert_to_tunisian(alert_type: str, message: str) -> str:
    """
    Simple translation helper for common alerts
    """
    translations = {
        "sensor_offline": "الحساس ما يخدمش",
        "low_moisture": "التربة ناشفة برشة",
        "pump_error": "المضخة فيها مشكل",
        "high_temperature": "الجو سخون برشة"
    }
    
    return translations.get(alert_type, message)
