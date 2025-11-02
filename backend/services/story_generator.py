"""
Story Generator Service - Tunisian Dialect
Generates contextual stories with relatable comparisons
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
from utils.image_helper import get_icon_with_fallback, get_emoji_fallback
import random


class TunisianStoryGenerator:
    """
    Generates stories in Tunisian dialect based on farm data
    """
    
    def __init__(self):
        from .story_templates import TEMPLATES, COMPARISONS, ICON_MAPPINGS
        self.templates = TEMPLATES
        self.comparisons = COMPARISONS
        self.icons = ICON_MAPPINGS
    
    def generate_soil_status_story(
        self,
        moisture: float,
        temperature: float,
        last_watered: Optional[datetime],
        weather_forecast: Optional[Dict]
    ) -> Dict:
        """Generate soil status story"""
        
        # Determine scenario
        if moisture < 35:
            scenario = "critical_low"
            urgency = "urgent"
        elif moisture < 50:
            scenario = "moderate_dry"
            urgency = "concerned"
        elif moisture <= 70:
            scenario = "optimal"
            urgency = "happy"
        else:
            scenario = "too_wet"
            urgency = "warning"
        
        template = self.templates["soil_status"][scenario]
        
        # Build story
        story_parts = [random.choice(template["opening"])]
        
        if "severity" in template:
            story_parts.append(random.choice(template["severity"]))
        elif "status" in template:
            story_parts.append(random.choice(template["status"]))
        
        # Add context
        days_since = self._days_since(last_watered) if last_watered else None
        if temperature > 35:
            story_parts.append("الحر شديد اليوم")
        elif temperature > 30:
            story_parts.append("الجو سخون شوية")
        
        if days_since and days_since >= 2:
            story_parts.append(f"ما سقّيناش من {self._days_to_tunisian(days_since)}")
        
        if "action" in template:
            story_parts.append(random.choice(template["action"]))
        elif "recommendation" in template:
            story_parts.append(random.choice(template["recommendation"]))
        
        if "encouragement" in template:
            story_parts.append(random.choice(template["encouragement"]))
        
        main_text = ". ".join(story_parts) + "."
        
        return {
            "story": {
                "title": "حالة التربة",
                "main_text": main_text,
                "subtitle": self._build_subtitle(last_watered, moisture),
                "tone": urgency
            },
            "icons": self._select_icons(scenario, temperature),
            "actions": self._generate_actions(scenario, moisture),
            "metrics": {
                "visible": False,
                "data": {
                    "moisture": f"{moisture:.0f}%",
                    "temp": f"{temperature:.0f}°"
                }
            }
        }
    
    def generate_savings_story(
        self,
        total_liters: float,
        manual_estimate: float,
        cost_tnd: float,
        savings_tnd: float,
        period: str = "week"
    ) -> Dict:
        """Generate water savings story"""
        
        savings_liters = manual_estimate - total_liters
        bucket_comp = self._liters_to_buckets(savings_liters)
        tree_comp = self._liters_to_trees(savings_liters)
        money_comp = self._tnd_to_items(savings_tnd)
        
        period_tn = self._period_to_tunisian(period)
        
        story = f"وفّرنا {savings_liters:.0f} لتر ماء {period_tn}! هذا قد {bucket_comp}، كيما باش {tree_comp}. خلّصنا {cost_tnd:.1f} دينار برك، وفّرنا {savings_tnd:.1f} دينار على العادة."
        
        if savings_tnd >= 2:
            story += f" هذا {money_comp}!"
        
        return {
            "story": {
                "title": "قداش وفّرنا",
                "main_text": story,
                "tone": "happy_proud"
            },
            "icons": {
                "primary": {"name": "money_saved", "file": "coins_water.svg", "size": "large"},
                "emotion": {"name": "happy_face", "file": "face_happy.svg"}
            },
            "comparisons": [
                {"label": bucket_comp, "icon": "🪣"},
                {"label": tree_comp, "icon": "🫒"},
                {"label": money_comp, "icon": "🍞"}
            ]
        }
    
    def generate_weekly_summary_story(
        self,
        irrigations: List[Dict],
        total_water: float,
        weather_events: List[Dict]
    ) -> Dict:
        """Generate weekly summary"""
        
        count = len(irrigations)
        rain_days = sum(1 for w in weather_events if w.get("rain", False))
        
        story = f"سقّينا {self._number_to_tunisian(count)} مرّات هالجمعة. استعملنا {total_water:.0f} لتر ماء."
        
        if rain_days > 0:
            story += f" شتات {self._number_to_tunisian(rain_days)} مرّات، الشتا ساعدنا برشة."
        
        return {
            "story": {
                "title": "شنوة صار الجمعة الفايتة",
                "main_text": story,
                "tone": "neutral_positive"
            },
            "timeline": self._build_timeline(irrigations, weather_events)
        }
    
    def generate_irrigation_needed_story(
        self,
        moisture: float,
        optimal_min: float,
        temperature: float,
        crop_type: str = "tomatoes"
    ) -> Dict:
        """Generate irrigation decision story"""
        
        crop_tn = self._crop_to_tunisian(crop_type)
        
        if moisture < optimal_min - 10:
            story = f"إيه يا مبروكة، {crop_tn} يحتاجو ماء دلوقتي! الرطوبة في {moisture:.0f}%، لازم نسقي توّة."
            answer = "إيه، لازم نسقي دلوقتي"
            urgency = "urgent"
        elif moisture < optimal_min:
            story = f"{crop_tn} يحتاجو ماء قريب. الرطوبة في {moisture:.0f}%. نسقيو العشية يكون أحسن."
            answer = "إيه، نسقي العشية"
            urgency = "concerned"
        else:
            story = f"لا يا مبروكة، {crop_tn} مليحين. الرطوبة في {moisture:.0f}%، مضبوطة مليح."
            answer = "لا، الزرع مليح"
            urgency = "happy"
        
        return {
            "story": {
                "title": "لازم نسقي دلوقتي؟",
                "main_text": story,
                "subtitle": answer,
                "tone": urgency
            }
        }
    
    # Helper methods
    def _days_since(self, dt: Optional[datetime]) -> int:
        if not dt:
            return 999
        return (datetime.utcnow() - dt).days
    
    def _days_to_tunisian(self, days: int) -> str:
        if days == 1:
            return "البارح"
        elif days == 2:
            return "يومين"
        else:
            return f"{days} أيام"
    
    def _number_to_tunisian(self, num: int) -> str:
        numbers = {1: "مرّة", 2: "مرّتين", 3: "ثلاثة", 4: "أربعة", 5: "خمسة"}
        return numbers.get(num, str(num))
    
    def _period_to_tunisian(self, period: str) -> str:
        periods = {"day": "اليوم", "week": "الجمعة الفايتة", "month": "الشهر الفايت"}
        return periods.get(period, period)
    
    def _crop_to_tunisian(self, crop: str) -> str:
        crops = {"tomatoes": "الطماطم", "onions": "البصل", "mint": "النعناع"}
        return crops.get(crop.lower(), crop)
    
    def _liters_to_buckets(self, liters: float) -> str:
        buckets = int(liters / 20)
        if buckets <= 1:
            return "جردل كبير"
        elif buckets == 2:
            return "جردلين كبار"
        else:
            return f"{buckets} جرادل كبار"
    
    def _liters_to_trees(self, liters: float) -> str:
        trees = int(liters / 200)
        if trees == 0:
            return "تسقي شجيرة صغيرة"
        elif trees == 1:
            return "تسقي شجرة زيتون"
        else:
            return f"تسقي {trees} شجرات زيتون"
    
    def _tnd_to_items(self, tnd: float) -> str:
        breads = int(tnd / 0.5)
        if breads <= 1:
            return "ثمن خبزة"
        else:
            return f"ثمن {breads} خبزات"
    
    def _build_subtitle(self, last_watered: Optional[datetime], moisture: float) -> str:
        if last_watered:
            days = self._days_since(last_watered)
            if days == 0:
                return "سقّينا اليوم"
            else:
                return f"آخر مرّة سقّينا: {self._days_to_tunisian(days)}"
        return f"الرطوبة: {moisture:.0f}%"
    
    def _select_icons(self, scenario: str, temperature: float) -> Dict:
        icon_map = self.icons["scenarios"].get(scenario, {})
        context = []
        if temperature > 35:
            context.append({"name": "sun_extreme", "file": "sun_extreme.svg"})
        
        return {
            "primary": {"name": scenario, "file": icon_map.get("primary", "plant.svg"), "size": "large"},
            "context": context,
            "emotion": {"name": "emotion", "file": icon_map.get("emotion", "face_neutral.svg")}
        }
    
    def _generate_actions(self, scenario: str, moisture: float) -> List[Dict]:
        if scenario == "critical_low":
            return [{
                "id": "irrigate_now",
                "label": "سقّي دلوقتي",
                "icon": "💧",
                "style": "primary",
                "color": "red"
            }]
        elif scenario == "moderate_dry":
            return [{
                "id": "schedule",
                "label": "سقّي العشية",
                "icon": "⏰",
                "style": "primary",
                "color": "orange"
            }]
        else:
            return [{
                "id": "details",
                "label": "شوف التفاصيل",
                "icon": "📊",
                "style": "secondary",
                "color": "gray"
            }]
    
    def _build_timeline(self, irrigations: List[Dict], weather: List[Dict]) -> List[Dict]:
        days = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
        timeline = []
        
        for irr in irrigations[:4]:
            day_idx = irr["date"].weekday()
            time = "الصباح" if irr["date"].hour < 12 else "العشية"
            timeline.append({
                "day": days[day_idx],
                "event": f"سقّينا {time}",
                "icon": "💧"
            })
        
        return timeline


# Create singleton instance
story_generator = TunisianStoryGenerator()
