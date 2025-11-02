from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import IrrigationEvent
from config import settings

class SafetyValidator:
    """
    Validates irrigation requests against safety rules
    """
    
    @staticmethod
    def check_daily_limit(db: Session, requested_liters: float) -> tuple[bool, str]:
        """
        Check if adding this irrigation would exceed daily water limit
        
        Returns:
            (is_valid, error_message)
        """
        from utils.calculator import calculate_daily_water_usage
        
        today_usage = calculate_daily_water_usage(db)
        total_with_request = today_usage + requested_liters
        
        if total_with_request > settings.MAX_DAILY_WATER_LITERS:
            return False, f"Daily limit exceeded: {total_with_request:.0f}L / {settings.MAX_DAILY_WATER_LITERS:.0f}L"
        
        return True, ""
    
    @staticmethod
    def check_pump_cooldown(db: Session) -> tuple[bool, str]:
        """
        Check if pump has had sufficient cooldown time
        
        Returns:
            (is_valid, error_message)
        """
        cooldown_time = datetime.utcnow() - timedelta(minutes=settings.MIN_PUMP_INTERVAL_MINUTES)
        
        recent_event = db.query(IrrigationEvent)\
            .filter(
                IrrigationEvent.end_time >= cooldown_time,
                IrrigationEvent.status.in_(["completed", "active"])
            )\
            .first()
        
        if recent_event:
            if recent_event.status == "active":
                return False, "Pump is currently running"
            
            time_since = datetime.utcnow() - recent_event.end_time
            minutes_remaining = settings.MIN_PUMP_INTERVAL_MINUTES - int(time_since.total_seconds() / 60)
            return False, f"Pump cooldown: wait {minutes_remaining} more minutes"
        
        return True, ""
    
    @staticmethod
    def check_active_irrigation(db: Session) -> tuple[bool, str]:
        """
        Check if there's already an active irrigation
        
        Returns:
            (is_valid, error_message)
        """
        active = db.query(IrrigationEvent)\
            .filter(IrrigationEvent.status == "active")\
            .first()
        
        if active:
            return False, f"Irrigation already in progress (Event ID: {active.id})"
        
        return True, ""
    
    @staticmethod
    def validate_duration(duration_minutes: int) -> tuple[bool, str]:
        """
        Validate irrigation duration
        
        Returns:
            (is_valid, error_message)
        """
        if duration_minutes <= 0:
            return False, "Duration must be positive"
        
        if duration_minutes > 120:
            return False, "Duration cannot exceed 120 minutes (2 hours)"
        
        return True, ""
    
    @staticmethod
    def validate_water_amount(liters: float) -> tuple[bool, str]:
        """
        Validate water amount
        
        Returns:
            (is_valid, error_message)
        """
        if liters <= 0:
            return False, "Water amount must be positive"
        
        if liters > 1000:
            return False, "Water amount cannot exceed 1000 liters per irrigation"
        
        return True, ""
    
    @staticmethod
    def validate_all(db: Session, duration_minutes: int, water_liters: float) -> tuple[bool, str]:
        """
        Run all validations
        
        Returns:
            (is_valid, error_message)
        """
        # Check duration
        valid, msg = SafetyValidator.validate_duration(duration_minutes)
        if not valid:
            return False, msg
        
        # Check water amount
        valid, msg = SafetyValidator.validate_water_amount(water_liters)
        if not valid:
            return False, msg
        
        # Check active irrigation
        valid, msg = SafetyValidator.check_active_irrigation(db)
        if not valid:
            return False, msg
        
        # Check cooldown
        valid, msg = SafetyValidator.check_pump_cooldown(db)
        if not valid:
            return False, msg
        
        # Check daily limit
        valid, msg = SafetyValidator.check_daily_limit(db, water_liters)
        if not valid:
            return False, msg
        
        return True, "All safety checks passed"
