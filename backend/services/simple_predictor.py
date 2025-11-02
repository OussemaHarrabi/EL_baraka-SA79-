"""
Simple Rule-Based Irrigation Predictor - Tunisian Dialect
No ML, no training, just smart agricultural logic
All responses in Tunisian Arabic for Mabrouka!
"""

from datetime import datetime, timedelta
from typing import Dict, Any


class SimplePredictor:
    """
    Lightweight rule-based prediction system
    Based on FAO irrigation guidelines and common farming practices
    All messages in Tunisian Arabic dialect
    """
    
    def __init__(self):
        # Crop water requirements (for tomatoes)
        self.optimal_moisture_min = 55
        self.optimal_moisture_max = 70
        self.critical_moisture = 40
        
        # Growth stage coefficients (Kc values)
        self.kc_coefficients = {
            'initial': 0.6,      # First 30 days
            'development': 0.8,  # 30-60 days
            'mid': 1.15,         # 60-120 days
            'late': 0.8          # 120+ days
        }
    
    def predict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main prediction function with Tunisian Arabic responses
        
        Args:
            data: {
                'moisture': current soil moisture %,
                'temp': current temperature °C,
                'humidity': air humidity %,
                'rain_forecast': rain probability %,
                'days_since_last_water': days,
                'hour': current hour (0-23)
            }
        
        Returns:
            Prediction with action, amount, timing, reasoning in Tunisian
        """
        
        # Extract data
        moisture = data.get('moisture', 50)
        temp = data.get('temp', 25)
        humidity = data.get('humidity', 60)
        rain_prob = data.get('rain_forecast', 0)
        days_since = data.get('days_since_last_water', 0)
        current_hour = data.get('hour', datetime.now().hour)
        
        # ================================================================
        # STEP 1: SAFETY CHECKS (Hard Rules) - Tunisian Messages
        # ================================================================
        
        # Rule 1: CRITICAL - Soil too dry
        if moisture < self.critical_moisture:
            return {
                'action': 'IRRIGATE_NOW',
                'should_irrigate': True,
                'urgency': 'CRITICAL',
                'water_liters': 150,
                'duration_minutes': 21,
                'optimal_time': 'NOW',
                'confidence': 1.0,
                'reason_tn': f'عاجل! التربة ناشفة برشة ({moisture:.1f}%)، لازم نسقي توّا!',
                'reason_en': f'URGENT: Soil critically dry at {moisture:.1f}%',
                'advice_tn': 'شدّ الموتور دلوقتي، الزرع في خطر!',
                'method': 'safety_rule'
            }
        
        # Rule 2: Soil already wet enough
        if moisture >= self.optimal_moisture_max:
            return {
                'action': 'WAIT',
                'should_irrigate': False,
                'urgency': 'NONE',
                'reason_tn': f'التربة مليحة ({moisture:.1f}%)، ما تحتاجش ماء دلوقتي',
                'reason_en': f'Soil moisture optimal at {moisture:.1f}%',
                'advice_tn': 'استنّى شوية، الزرع مرتاح',
                'confidence': 1.0,
                'next_check_hours': 12,
                'method': 'safety_rule'
            }
        
        # Rule 3: Heavy rain expected
        if rain_prob > 70:
            return {
                'action': 'WAIT',
                'should_irrigate': False,
                'urgency': 'NONE',
                'reason_tn': f'باش تشتي قريب ({rain_prob}%)، ربي باش يسقي',
                'reason_en': f'Heavy rain expected ({rain_prob}%)',
                'advice_tn': 'وفّر الماء، الشتا جاية',
                'confidence': 0.9,
                'next_check_hours': 12,
                'method': 'weather_rule'
            }
        
        # Rule 4: Too soon after last watering
        if days_since < 0.5:  # Less than 12 hours
            return {
                'action': 'WAIT',
                'should_irrigate': False,
                'urgency': 'NONE',
                'reason_tn': 'سقينا قريب، الموتور يستنّى شوية',
                'reason_en': 'Recently watered (less than 12 hours ago)',
                'advice_tn': 'خلّي التربة تشرب الماء مليح',
                'confidence': 1.0,
                'next_check_hours': 6,
                'method': 'safety_rule'
            }
        
        # ================================================================
        # STEP 2: CALCULATE SCORES
        # ================================================================
        
        # Moisture deficit score (0-100)
        optimal_center = (self.optimal_moisture_min + self.optimal_moisture_max) / 2
        moisture_deficit = max(0, optimal_center - moisture)
        moisture_score = min(100, (moisture_deficit / optimal_center) * 100)
        
        # Heat stress score (0-100)
        if temp < 25:
            heat_score = 0
        elif temp < 30:
            heat_score = (temp - 25) * 10
        elif temp < 35:
            heat_score = 50 + (temp - 30) * 10
        else:
            heat_score = 100
        
        # Time urgency score (0-100)
        if days_since < 1:
            time_score = 0
        elif days_since < 2:
            time_score = 30
        elif days_since < 3:
            time_score = 60
        else:
            time_score = 100
        
        # Rain risk score (0-100)
        if rain_prob < 20:
            rain_score = 0  # No rain - need to water
        elif rain_prob < 40:
            rain_score = 30  # Light rain possible - maybe wait
        elif rain_prob < 70:
            rain_score = 70  # Moderate rain - probably wait
        else:
            rain_score = 100  # Heavy rain - definitely wait
        
        # ================================================================
        # STEP 3: COMBINED DECISION SCORE
        # ================================================================
        
        # Weighted average (weights sum to 1.0)
        decision_score = (
            moisture_score * 0.4 +    # Moisture is most important
            heat_score * 0.25 +        # Heat increases need
            time_score * 0.25 +        # Time since last water
            (100 - rain_score) * 0.1   # Rain reduces need (inverted)
        )
        
        # ================================================================
        # STEP 4: MAKE DECISION
        # ================================================================
        
        should_irrigate = decision_score >= 50
        
        if not should_irrigate:
            return {
                'action': 'WAIT',
                'should_irrigate': False,
                'urgency': 'LOW',
                'reason_tn': self._build_wait_reason_tn(moisture, temp, rain_prob, days_since),
                'reason_en': self._build_wait_reason(moisture, temp, rain_prob, days_since),
                'advice_tn': 'تحقق بعد شوية، الوضع مليح',
                'confidence': (100 - decision_score) / 100,
                'next_check_hours': 6,
                'decision_score': round(decision_score, 1),
                'method': 'score_based'
            }
        
        # ================================================================
        # STEP 5: CALCULATE WATER AMOUNT
        # ================================================================
        
        # Base water needed (liters per 1% moisture increase)
        # Assuming 200m² field, 30cm root depth
        liters_per_percent = 60
        
        water_needed = moisture_deficit * liters_per_percent
        
        # Adjust for temperature (hot weather = more water)
        if temp > 30:
            water_needed *= 1.2
        elif temp > 35:
            water_needed *= 1.4
        
        # Adjust for time since last watering (soil compaction)
        if days_since > 3:
            water_needed *= 1.15
        
        # Adjust for expected rain (reduce if light rain coming)
        if 20 < rain_prob < 40:
            water_needed *= 0.8  # Reduce by 20%
        
        # Safety bounds
        water_needed = max(60, min(250, water_needed))
        
        # ================================================================
        # STEP 6: DETERMINE OPTIMAL TIME
        # ================================================================
        
        optimal_hour = self._calculate_optimal_time(temp, current_hour)
        
        # Calculate duration (assuming 7 L/min flow rate)
        duration = int(water_needed / 7)
        
        # ================================================================
        # STEP 7: BUILD TUNISIAN RESPONSE
        # ================================================================
        
        return {
            'action': 'IRRIGATE',
            'should_irrigate': True,
            'urgency': 'HIGH' if decision_score > 70 else 'MEDIUM',
            'water_liters': round(water_needed, 1),
            'duration_minutes': duration,
            'optimal_hour': optimal_hour,
            'optimal_time': f'{optimal_hour:02d}:00',
            'optimal_time_tn': self._format_time_tn(optimal_hour),
            'confidence': decision_score / 100,
            'reason_tn': self._build_irrigate_reason_tn(moisture, temp, rain_prob, days_since),
            'reason_en': self._build_irrigate_reason(moisture, temp, rain_prob, days_since),
            'advice_tn': self._build_advice_tn(temp, optimal_hour, water_needed),
            'decision_score': round(decision_score, 1),
            'breakdown': {
                'moisture_deficit': round(moisture_deficit, 1),
                'moisture_score': round(moisture_score, 1),
                'heat_score': round(heat_score, 1),
                'time_score': round(time_score, 1),
                'rain_score': round(rain_score, 1)
            },
            'method': 'score_based'
        }
    
    def _calculate_optimal_time(self, temp: float, current_hour: int) -> int:
        """
        Determine best time to water
        """
        # Hot weather (>28°C) - prefer evening
        if temp > 28:
            # If it's already evening (17-20), water now
            if 17 <= current_hour <= 20:
                return current_hour
            # Otherwise schedule for 18:00 (6 PM)
            return 18
        
        # Moderate weather - morning is fine
        else:
            # If it's morning (5-9), water now
            if 5 <= current_hour <= 9:
                return current_hour
            # Otherwise schedule for 6:00 AM
            return 6
    
    def _format_time_tn(self, hour: int) -> str:
        """Format time in Tunisian style"""
        if hour == 6:
            return "الصباح الباكر (6 صباحاً)"
        elif hour == 18:
            return "العشية (6 مساءً)"
        elif 5 <= hour <= 11:
            return f"الصباح ({hour} صباحاً)"
        elif 12 <= hour <= 17:
            return f"بعد الظهر ({hour})"
        else:
            return f"الليل ({hour})"
    
    def _build_irrigate_reason_tn(self, moisture, temp, rain_prob, days_since) -> str:
        """
        Build Tunisian reason for irrigation
        """
        reasons = []
        
        if moisture < self.optimal_moisture_min:
            diff = self.optimal_moisture_min - moisture
            if diff > 15:
                reasons.append(f"التربة ناشفة برشة ({moisture:.1f}%)")
            else:
                reasons.append(f"التربة بدات تنشف ({moisture:.1f}%)")
        
        if temp > 35:
            reasons.append(f"الحر جهنّم ({temp:.1f}°)")
        elif temp > 30:
            reasons.append(f"الجو سخون برشة ({temp:.1f}°)")
        
        if days_since >= 3:
            reasons.append(f"ما سقيناش من {int(days_since)} أيام")
        elif days_since >= 2:
            reasons.append("وقت طويل ما سقيناش")
        
        if rain_prob < 20:
            reasons.append("ما فماش شتا في الأفق")
        
        return " • ".join(reasons) if reasons else "وقت مضبوط للسقي"
    
    def _build_irrigate_reason(self, moisture, temp, rain_prob, days_since) -> str:
        """
        Build English reason for irrigation (for logs)
        """
        reasons = []
        
        if moisture < self.optimal_moisture_min:
            reasons.append(f"Soil moisture at {moisture:.1f}% (below optimal)")
        
        if temp > 30:
            reasons.append(f"High temperature ({temp:.1f}°C)")
        
        if days_since >= 2:
            reasons.append(f"Last watered {days_since:.1f} days ago")
        
        if rain_prob < 20:
            reasons.append("No rain forecast")
        
        return " | ".join(reasons) if reasons else "Optimal irrigation time"
    
    def _build_wait_reason_tn(self, moisture, temp, rain_prob, days_since) -> str:
        """
        Build Tunisian reason for waiting
        """
        if moisture >= self.optimal_moisture_min:
            return f"التربة فيها ماء كافي ({moisture:.1f}%)"
        
        if rain_prob >= 40:
            return f"باش تشتي قريب ({rain_prob}%)، استنّى"
        
        if days_since < 1:
            return "سقينا قريب، التربة مازالت رطبة"
        
        return "الوضع مليح، نراقبو"
    
    def _build_wait_reason(self, moisture, temp, rain_prob, days_since) -> str:
        """
        Build English reason for waiting
        """
        if moisture >= self.optimal_moisture_min:
            return f"Soil moisture adequate at {moisture:.1f}%"
        
        if rain_prob >= 40:
            return f"Rain likely ({rain_prob}%)"
        
        if days_since < 1:
            return "Recently watered"
        
        return "Current conditions acceptable"
    
    def _build_advice_tn(self, temp: float, optimal_hour: int, water_liters: float) -> str:
        """
        Build Tunisian advice
        """
        # Convert liters to buckets (assuming 20L bucket)
        buckets = int(water_liters / 20)
        
        advice = []
        
        # Time advice
        if temp > 28:
            if optimal_hour >= 17:
                advice.append("سقّي العشية باش الماء ما يتبخّرش")
            else:
                advice.append(f"استنّى للعشية ({optimal_hour}:00)")
        else:
            if 5 <= optimal_hour <= 9:
                advice.append("سقّي الصباح الباكر")
            else:
                advice.append(f"سقّي الصباح ({optimal_hour}:00)")
        
        # Amount advice
        if buckets > 0:
            advice.append(f"تحتاج تقريباً {buckets} بطاطي ماء")
        
        return " • ".join(advice)
    
    def predict_week(self, current_data: Dict, weather_forecast: list) -> list:
        """
        Predict irrigation needs for next 7 days - Tunisian responses
        
        Args:
            current_data: Current sensor readings
            weather_forecast: List of 7 daily forecasts
        
        Returns:
            List of daily predictions in Tunisian
        """
        predictions = []
        
        # Start with current moisture
        moisture = current_data.get('moisture', 60)
        
        days_tn = ["اليوم", "غدوة", "بعد غدوة", "اليوم الرابع", "اليوم الخامس", "اليوم السادس", "اليوم السابع"]
        
        for day, forecast in enumerate(weather_forecast[:7]):
            # Simulate moisture decay
            temp = forecast.get('temp', 25)
            rain_prob = forecast.get('rain_prob', 0)
            
            # Daily ET (evapotranspiration) - simplified
            if temp < 25:
                daily_et = 3
            elif temp < 30:
                daily_et = 5
            elif temp < 35:
                daily_et = 7
            else:
                daily_et = 9
            
            # Moisture decreases by ET amount
            moisture -= daily_et * 0.8
            
            # Rain adds moisture
            if rain_prob > 70:
                moisture += 15  # Heavy rain
            elif rain_prob > 40:
                moisture += 8   # Moderate rain
            elif rain_prob > 20:
                moisture += 3   # Light rain
            
            # Clamp moisture
            moisture = max(30, min(80, moisture))
            
            # Predict for this day
            day_data = {
                'moisture': moisture,
                'temp': temp,
                'humidity': forecast.get('humidity', 60),
                'rain_forecast': rain_prob,
                'days_since_last_water': 0 if moisture > 60 else 1,
                'hour': 6
            }
            
            prediction = self.predict(day_data)
            
            # If irrigation happens, reset moisture
            if prediction['should_irrigate']:
                moisture = 62  # Reset to middle of optimal range
            
            # Build Tunisian summary
            if prediction['action'] == 'IRRIGATE' or prediction['action'] == 'IRRIGATE_NOW':
                action_tn = f"سقّي ({prediction.get('water_liters', 0):.0f} لتر)"
            else:
                action_tn = "ما تسقيش"
            
            predictions.append({
                'date': (datetime.now() + timedelta(days=day)).date().isoformat(),
                'day_tn': days_tn[day] if day < len(days_tn) else f"اليوم {day+1}",
                'action': prediction['action'],
                'action_tn': action_tn,
                'water_liters': prediction.get('water_liters', 0),
                'reason_tn': prediction.get('reason_tn', ''),
                'reason_en': prediction['reason_en'] if 'reason_en' in prediction else prediction.get('reason', ''),
                'moisture_forecast': round(moisture, 1),
                'temp_forecast': temp,
                'rain_prob': rain_prob
            })
        
        return predictions
