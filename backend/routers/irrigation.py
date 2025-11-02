from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import datetime
import asyncio
import logging

from database import get_db
from services.ai_engine import AIEngine
from services.mqtt_handler import mqtt_handler
from models import IrrigationEvent
from schemas import IrrigationDecisionResponse, IrrigationStartRequest, IrrigationEventResponse
from utils.validators import SafetyValidator

router = APIRouter()
ai_engine = AIEngine()
logger = logging.getLogger(__name__)

@router.get("/recommend", response_model=IrrigationDecisionResponse)
async def get_recommendation(
    crop: str = "tomatoes",
    db: Session = Depends(get_db)
):
    """
    Get AI recommendation for irrigation
    
    Args:
        crop: Crop type (tomatoes, onions, mint)
    
    Returns:
        Decision with action, reason, water amount, duration, confidence
    """
    try:
        decision = await ai_engine.make_decision(db, crop)
        return decision
    except Exception as e:
        logger.error(f"Recommendation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start")
async def start_irrigation(
    request: IrrigationStartRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Start irrigation (manual or auto-approved)
    
    This endpoint:
    1. Validates the request
    2. Creates an irrigation event
    3. Sends MQTT command to pump
    4. Schedules auto-stop
    """
    # Validate request
    is_valid, error_msg = SafetyValidator.validate_all(
        db,
        request.duration_minutes,
        request.water_liters
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    try:
        # Create event record
        event = IrrigationEvent(
            start_time=datetime.utcnow(),
            planned_duration_min=request.duration_minutes,
            planned_volume_liters=request.water_liters,
            trigger_type=request.trigger_type,
            user_approved=True,
            user_id=request.user_id,
            status="active",
            decision_reason=f"Manual irrigation started by {request.user_id}"
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        
        # Send MQTT command to pump
        mqtt_handler.publish("farm/actuators/pump", {
            "action": "START",
            "duration_seconds": request.duration_minutes * 60,
            "event_id": event.id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        logger.info(f"Irrigation started: Event {event.id}, Duration {request.duration_minutes}min")
        
        # Schedule auto-stop
        background_tasks.add_task(
            auto_stop_irrigation,
            event.id,
            request.duration_minutes * 60,
            db
        )
        
        return {
            "status": "started",
            "event_id": event.id,
            "message": f"Irrigation started for {request.duration_minutes} minutes",
            "estimated_completion": (datetime.utcnow().timestamp() + request.duration_minutes * 60)
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to start irrigation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start irrigation: {str(e)}")


@router.post("/stop/{event_id}")
async def stop_irrigation(
    event_id: int,
    db: Session = Depends(get_db)
):
    """
    Emergency stop irrigation
    
    Args:
        event_id: ID of the irrigation event to stop
    """
    event = db.query(IrrigationEvent).filter(IrrigationEvent.id == event_id).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    if event.status != "active":
        raise HTTPException(status_code=400, detail=f"Event is not active (status: {event.status})")
    
    try:
        # Send stop command
        mqtt_handler.publish("farm/actuators/pump", {
            "action": "STOP",
            "event_id": event_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Update event
        event.end_time = datetime.utcnow()
        event.status = "completed"
        event.actual_duration_min = int((event.end_time - event.start_time).total_seconds() / 60)
        db.commit()
        
        logger.info(f"Irrigation stopped: Event {event_id}")
        
        return {
            "status": "stopped",
            "event_id": event_id,
            "actual_duration_min": event.actual_duration_min
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to stop irrigation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to stop irrigation: {str(e)}")


@router.get("/status/{event_id}", response_model=IrrigationEventResponse)
async def get_irrigation_status(
    event_id: int,
    db: Session = Depends(get_db)
):
    """
    Get status of an irrigation event
    """
    event = db.query(IrrigationEvent).filter(IrrigationEvent.id == event_id).first()
    
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    return event


@router.get("/active")
async def get_active_irrigation(
    db: Session = Depends(get_db)
):
    """
    Get currently active irrigation event (if any)
    """
    event = db.query(IrrigationEvent)\
        .filter(IrrigationEvent.status == "active")\
        .first()
    
    if not event:
        return {"status": "none", "message": "No active irrigation"}
    
    # Calculate progress
    elapsed = (datetime.utcnow() - event.start_time).total_seconds() / 60
    progress = min(100, (elapsed / event.planned_duration_min) * 100)
    
    return {
        "status": "active",
        "event_id": event.id,
        "start_time": event.start_time.isoformat(),
        "planned_duration_min": event.planned_duration_min,
        "elapsed_min": int(elapsed),
        "progress_percent": round(progress, 1),
        "trigger_type": event.trigger_type
    }


@router.get("/history")
async def get_irrigation_history(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get irrigation history
    
    Args:
        limit: Number of events to return (default: 10)
    """
    events = db.query(IrrigationEvent)\
        .order_by(IrrigationEvent.start_time.desc())\
        .limit(limit)\
        .all()
    
    return {
        "total": len(events),
        "events": [
            {
                "id": e.id,
                "start_time": e.start_time.isoformat(),
                "end_time": e.end_time.isoformat() if e.end_time else None,
                "duration_min": e.actual_duration_min or e.planned_duration_min,
                "water_liters": e.actual_volume_liters or e.planned_volume_liters,
                "trigger_type": e.trigger_type,
                "status": e.status
            }
            for e in events
        ]
    }


@router.get("/predict-week")
async def predict_weekly_irrigation(
    db: Session = Depends(get_db)
):
    """
    Predict irrigation schedule for next 7 days
    Returns predictions in Tunisian Arabic
    """
    try:
        prediction = await ai_engine.predict_week(db)
        return prediction
    except Exception as e:
        logger.error(f"Weekly prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def auto_stop_irrigation(event_id: int, delay_seconds: int, db: Session):
    """
    Background task to auto-stop pump after duration
    
    Args:
        event_id: Irrigation event ID
        delay_seconds: Seconds to wait before stopping
        db: Database session
    """
    try:
        await asyncio.sleep(delay_seconds)
        
        # Get fresh DB session
        from database import SessionLocal
        db = SessionLocal()
        
        try:
            event = db.query(IrrigationEvent).filter(IrrigationEvent.id == event_id).first()
            
            if event and event.status == "active":
                # Send stop command
                mqtt_handler.publish("farm/actuators/pump", {
                    "action": "STOP",
                    "event_id": event_id,
                    "reason": "auto_stop",
                    "timestamp": datetime.utcnow().isoformat()
                })
                
                # Update event
                event.end_time = datetime.utcnow()
                event.status = "completed"
                event.actual_duration_min = int((event.end_time - event.start_time).total_seconds() / 60)
                db.commit()
                
                logger.info(f"Auto-stopped irrigation: Event {event_id}")
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error in auto-stop: {e}")
