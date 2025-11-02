import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

from models import SensorReading, CropConfiguration, IrrigationEvent
from services.weather_service import WeatherService
from services.simple_predictor import SimplePredictor
from config import settings

logger = logging.getLogger(__name__)

class AIEngine:
    """
    AI-powered irrigation decision engine
    Combines rule-based logic with ML inference (when available)
    """
    
    def __init__(self):
        self.weather_service = WeatherService()
        self.predictor = SimplePredictor()
        logger.info("Simple predictor initialized with Tunisian dialect support")
    
    async def make_decision(self, db: Session, crop_name: str = "tomatoes") -> dict:
        """
        Main decision function using simple predictor with Tunisian dialect
        
        Args:
            db: Database session
            crop_name: Name of crop
        
        Returns:
            Decision dict with action, reason in Tunisian, water amount, etc.
        """
        try:
            # 1. Get latest sensor data
            latest_reading = db.query(SensorReading)\
                .filter(SensorReading.node_id == "soil_1")\
                .order_by(SensorReading.timestamp.desc())\
                .first()
            
            if not latest_reading:
                return {
                    "action": "ERROR",
                    "should_irrigate": False,
                    "reason_tn": "ما فماش معلومات من الحساسات",
                    "reason_en": "No sensor data available",
                    "water_liters": 0,
                    "duration_minutes": 0,
                    "confidence": 0
                }
            
            # 2. Get weather forecast
            try:
                weather = await self.weather_service.get_current_weather()
                forecast = await self.weather_service.get_forecast(days=1)
                rain_prob = forecast.get("tomorrow", {}).get("rainProbability", 0)
            except Exception as e:
                logger.warning(f"Weather service error: {e}")
                weather = {"temp": latest_reading.temperature_celsius, "humidity": 60}
                rain_prob = 0
            
            # 3. Calculate days since last irrigation
            last_irrigation = db.query(IrrigationEvent)\
                .filter(IrrigationEvent.status == "completed")\
                .order_by(IrrigationEvent.end_time.desc())\
                .first()
            
            if last_irrigation and last_irrigation.end_time:
                days_since = (datetime.utcnow() - last_irrigation.end_time).total_seconds() / 86400
            else:
                days_since = 3  # Assume 3 days if no history
            
            # 4. Prepare input data for predictor
            input_data = {
                'moisture': latest_reading.moisture_percent,
                'temp': latest_reading.temperature_celsius,
                'humidity': weather.get('humidity', 60),
                'rain_forecast': rain_prob,
                'days_since_last_water': days_since,
                'hour': datetime.now().hour
            }
            
            # 5. Get prediction from simple predictor
            prediction = self.predictor.predict(input_data)
            
            # 6. Add scheduling info if irrigation recommended
            if prediction['should_irrigate']:
                optimal_hour = prediction['optimal_hour']
                now = datetime.now()
                
                if optimal_hour > now.hour:
                    scheduled = now.replace(hour=optimal_hour, minute=0, second=0, microsecond=0)
                else:
                    scheduled = (now + timedelta(days=1)).replace(hour=optimal_hour, minute=0, second=0, microsecond=0)
                
                prediction['scheduled_time'] = scheduled.isoformat()
            
            return prediction
            
        except Exception as e:
            logger.error(f"Error in AI decision: {e}")
            return {
                "action": "ERROR",
                "should_irrigate": False,
                "reason_tn": f"خطأ في النظام: {str(e)}",
                "reason_en": f"Decision engine error: {str(e)}",
                "water_liters": 0,
                "duration_minutes": 0,
                "confidence": 0
            }
    
    async def predict_week(self, db: Session) -> dict:
        """
        Predict irrigation for next 7 days with Tunisian responses
        
        Args:
            db: Database session
        
        Returns:
            Weekly predictions in Tunisian dialect
        """
        try:
            # Get current sensor data
            latest = db.query(SensorReading)\
                .filter(SensorReading.node_id == "soil_1")\
                .order_by(SensorReading.timestamp.desc())\
                .first()
            
            current_data = {
                'moisture': latest.moisture_percent if latest else 60
            }
            
            # Get 7-day weather forecast
            try:
                weather_forecast = await self.weather_service.get_forecast(days=7)
                
                # Convert to list format expected by predictor
                forecast_list = []
                for day_key in ["today", "tomorrow"] + [f"day{i}" for i in range(2, 8)]:
                    day_data = weather_forecast.get(day_key, {})
                    forecast_list.append({
                        'temp': day_data.get('temp', 25),
                        'humidity': day_data.get('humidity', 60),
                        'rain_prob': day_data.get('rainProbability', 0)
                    })
            except Exception as e:
                logger.warning(f"Weather forecast error: {e}, using defaults")
                # Use default forecast
                forecast_list = [
                    {'temp': 28, 'humidity': 60, 'rain_prob': 10}
                    for _ in range(7)
                ]
            
            # Get predictions
            predictions = self.predictor.predict_week(current_data, forecast_list)
            
            # Calculate totals
            total_water = sum(p.get('water_liters', 0) for p in predictions)
            irrigation_days = sum(1 for p in predictions if p['action'] in ['IRRIGATE', 'IRRIGATE_NOW'])
            
            # Build Tunisian summary
            if irrigation_days == 0:
                summary_tn = "ما تحتاجش سقي هالجمعة، التربة مليحة"
            elif irrigation_days == 1:
                summary_tn = f"باش نسقيو مرة وحدة، تقريباً {total_water:.0f} لتر"
            else:
                summary_tn = f"باش نسقيو {irrigation_days} مرات، مجموع {total_water:.0f} لتر"
            
            return {
                'predictions': predictions,
                'total_water_liters': round(total_water, 1),
                'irrigation_days': irrigation_days,
                'forecast_period': '7 days',
                'summary_tn': summary_tn,
                'summary_en': f'{irrigation_days} irrigation days, {total_water:.0f}L total'
            }
            
        except Exception as e:
            logger.error(f"Error in weekly prediction: {e}")
            return {
                'predictions': [],
                'total_water_liters': 0,
                'irrigation_days': 0,
                'forecast_period': '7 days',
                'summary_tn': f'خطأ في التوقعات: {str(e)}',
                'summary_en': f'Prediction error: {str(e)}'
            }
    
    def _get_default_crop_config(self, crop_name: str) -> CropConfiguration:
        """
        Get default crop configuration
        """
        defaults = {
            "tomatoes": {
                "optimal_moisture_min": 50,
                "optimal_moisture_max": 70,
                "critical_moisture_threshold": 40,
                "kc_initial": 0.6,
                "kc_mid": 1.15,
                "kc_late": 0.8,
                "soil_type": "loam"
            },
            "onions": {
                "optimal_moisture_min": 45,
                "optimal_moisture_max": 65,
                "critical_moisture_threshold": 35,
                "kc_initial": 0.5,
                "kc_mid": 1.05,
                "kc_late": 0.75,
                "soil_type": "loam"
            },
            "mint": {
                "optimal_moisture_min": 60,
                "optimal_moisture_max": 80,
                "critical_moisture_threshold": 50,
                "kc_initial": 0.6,
                "kc_mid": 1.1,
                "kc_late": 1.0,
                "soil_type": "loam"
            }
        }
        
        config_data = defaults.get(crop_name, defaults["tomatoes"])
        
        # Create temporary config object
        config = CropConfiguration(
            crop_name=crop_name,
            **config_data,
            initial_stage_days=30,
            development_stage_days=40,
            mid_stage_days=45,
            late_stage_days=30
        )
        
        return config
    
    def get_growth_stage(self, db: Session, crop_config: CropConfiguration) -> tuple:
        """
        Determine crop growth stage
        
        Returns:
            (stage_name, kc_value)
        """
        # Simplified: assume mid-season for demo
        # In production, track actual planting date
        return "mid", crop_config.kc_mid
