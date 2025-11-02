from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import IrrigationEvent, CropConfiguration, SensorReading
from config import settings
import logging

logger = logging.getLogger(__name__)

class RuleEngine:
    """
    Rule-based decision engine for irrigation control
    Provides safety overrides and fallback logic when ML is unavailable
    """
    
    def evaluate(
        self,
        reading: SensorReading,
        crop_config: CropConfiguration,
        weather_forecast: dict = None,
        db: Session = None
    ) -> dict:
        """
        Evaluate rules and return decision
        
        Args:
            reading: Latest sensor reading
            crop_config: Crop configuration
            weather_forecast: Weather data (optional)
            db: Database session (optional)
        
        Returns:
            Decision dict with override flag
        """
        
        # Rule 1: CRITICAL LOW MOISTURE (highest priority)
        if reading.moisture_percent < crop_config.critical_moisture_threshold:
            logger.warning(f"CRITICAL: Moisture at {reading.moisture_percent}%")
            return {
                "override": True,
                "action": "IRRIGATE",
                "reason": f"🚨 CRITICAL: Soil moisture at {reading.moisture_percent}% (threshold: {crop_config.critical_moisture_threshold}%)",
                "water_amount_liters": 150,
                "duration_minutes": int(150 / settings.DEFAULT_FLOW_RATE_LPM),
                "confidence": 1.0,
                "auto_execute": False,  # Still require approval for safety
                "rule_triggered": "CRITICAL_LOW_MOISTURE",
                "ml_used": False,
                "rule_override": True
            }
        
        # Rule 2: OVERSATURATED SOIL
        if reading.moisture_percent > crop_config.optimal_moisture_max + 10:
            logger.info(f"Soil oversaturated at {reading.moisture_percent}%")
            return {
                "override": True,
                "action": "SKIP",
                "reason": f"Soil oversaturated at {reading.moisture_percent}% (max: {crop_config.optimal_moisture_max}%)",
                "water_amount_liters": 0,
                "duration_minutes": 0,
                "confidence": 1.0,
                "auto_execute": True,
                "rule_triggered": "OVERSATURATED",
                "ml_used": False,
                "rule_override": True
            }
        
        # Rule 3: RECENT IRRIGATION COOLDOWN
        if db:
            cooldown_time = datetime.utcnow() - timedelta(minutes=settings.MIN_PUMP_INTERVAL_MINUTES)
            recent = db.query(IrrigationEvent)\
                .filter(
                    IrrigationEvent.end_time >= cooldown_time,
                    IrrigationEvent.status == "completed"
                )\
                .first()
            
            if recent:
                time_since = datetime.utcnow() - recent.end_time
                minutes_ago = int(time_since.total_seconds() / 60)
                logger.info(f"Pump cooldown: last irrigation {minutes_ago} minutes ago")
                return {
                    "override": True,
                    "action": "SKIP",
                    "reason": f"Pump cooldown period (last irrigation {minutes_ago} minutes ago)",
                    "water_amount_liters": 0,
                    "duration_minutes": 0,
                    "confidence": 1.0,
                    "auto_execute": True,
                    "rule_triggered": "COOLDOWN_PERIOD",
                    "ml_used": False,
                    "rule_override": True
                }
        
        # Rule 4: RAIN FORECAST (if weather data available)
        if weather_forecast and weather_forecast.get("rain_forecast_6h", 0) > 5:
            rain_mm = weather_forecast["rain_forecast_6h"]
            logger.info(f"Rain forecast: {rain_mm}mm in next 6 hours")
            return {
                "override": True,
                "action": "SKIP",
                "reason": f"Rain expected: {rain_mm}mm in next 6 hours",
                "water_amount_liters": 0,
                "duration_minutes": 0,
                "confidence": 0.85,
                "auto_execute": True,
                "rule_triggered": "RAIN_FORECAST",
                "ml_used": False,
                "rule_override": True
            }
        
        # Rule 5: OPTIMAL RANGE (no action needed)
        if crop_config.optimal_moisture_min <= reading.moisture_percent <= crop_config.optimal_moisture_max:
            logger.info(f"Moisture in optimal range: {reading.moisture_percent}%")
            return {
                "override": True,
                "action": "SKIP",
                "reason": f"Soil moisture optimal at {reading.moisture_percent}% (range: {crop_config.optimal_moisture_min}-{crop_config.optimal_moisture_max}%)",
                "water_amount_liters": 0,
                "duration_minutes": 0,
                "confidence": 1.0,
                "auto_execute": True,
                "rule_triggered": "OPTIMAL_RANGE",
                "ml_used": False,
                "rule_override": True
            }
        
        # No override needed, defer to ML or simple logic
        return {"override": False}
    
    def simple_decision(
        self,
        reading: SensorReading,
        crop_config: CropConfiguration,
        weather_forecast: dict = None
    ) -> dict:
        """
        Simple rule-based decision when ML is not available
        
        Returns:
            Decision dict
        """
        moisture = reading.moisture_percent
        optimal_avg = (crop_config.optimal_moisture_min + crop_config.optimal_moisture_max) / 2
        
        # Calculate deficit
        deficit = optimal_avg - moisture
        
        if deficit <= 0:
            action = "SKIP"
            water_needed = 0
            reason = f"Soil moisture adequate at {moisture}%"
        else:
            action = "IRRIGATE"
            # Simple calculation: 50 liters per 1% deficit
            water_needed = deficit * 50
            water_needed = min(water_needed, 200)  # Cap at 200L
            reason = f"Soil moisture at {moisture}% (target: {optimal_avg}%)"
        
        # Add weather context
        if weather_forecast:
            if weather_forecast.get("rain_forecast_6h", 0) > 2:
                reason += f" | Rain expected: {weather_forecast['rain_forecast_6h']}mm"
            if weather_forecast.get("temp", 0) > 30:
                reason += " | High temperature increases evaporation"
        
        duration = int(water_needed / settings.DEFAULT_FLOW_RATE_LPM) if water_needed > 0 else 0
        
        return {
            "action": action,
            "reason": reason,
            "water_amount_liters": round(water_needed, 2),
            "duration_minutes": duration,
            "confidence": 0.75,  # Lower confidence than ML
            "auto_execute": False,
            "scheduled_time": datetime.utcnow().isoformat(),
            "ml_used": False,
            "rule_override": False
        }
