"""
Test the simple predictor with Tunisian dialect
"""

from services.simple_predictor import SimplePredictor

predictor = SimplePredictor()

print("="*70)
print("🧪 TESTING SIMPLE PREDICTOR - TUNISIAN DIALECT")
print("="*70)

# Test Case 1: Dry soil, hot weather
print("\n" + "="*70)
print("TEST 1: التربة ناشفة، الجو سخون (Dry soil, hot weather)")
print("="*70)

result = predictor.predict({
    'moisture': 45,
    'temp': 33,
    'humidity': 50,
    'rain_forecast': 5,
    'days_since_last_water': 2.5,
    'hour': 14
})

print(f"Action: {result['action']}")
print(f"Should Irrigate: {result['should_irrigate']}")
print(f"Urgency: {result['urgency']}")
print(f"Water: {result.get('water_liters', 0):.1f} L")
print(f"Duration: {result.get('duration_minutes', 0)} min")
print(f"Optimal Time: {result.get('optimal_time_tn', result.get('optimal_time', 'N/A'))}")
print(f"\n🇹🇳 Reason (Tunisian): {result.get('reason_tn', result.get('reason', ''))}")
print(f"📊 Reason (English): {result.get('reason_en', result.get('reason', ''))}")
if 'advice_tn' in result:
    print(f"💡 Advice (Tunisian): {result['advice_tn']}")
print(f"Confidence: {result['confidence']:.0%}")
print(f"Decision Score: {result.get('decision_score', 'N/A')}")

# Test Case 2: Good moisture
print("\n" + "="*70)
print("TEST 2: التربة مليحة (Optimal moisture)")
print("="*70)

result = predictor.predict({
    'moisture': 62,
    'temp': 26,
    'humidity': 65,
    'rain_forecast': 15,
    'days_since_last_water': 1,
    'hour': 10
})

print(f"Action: {result['action']}")
print(f"Should Irrigate: {result['should_irrigate']}")
print(f"Urgency: {result['urgency']}")
print(f"\n🇹🇳 Reason (Tunisian): {result.get('reason_tn', result.get('reason', ''))}")
print(f"📊 Reason (English): {result.get('reason_en', result.get('reason', ''))}")
if 'advice_tn' in result:
    print(f"💡 Advice (Tunisian): {result['advice_tn']}")
print(f"Confidence: {result['confidence']:.0%}")

# Test Case 3: Rain expected
print("\n" + "="*70)
print("TEST 3: باش تشتي (Rain expected)")
print("="*70)

result = predictor.predict({
    'moisture': 50,
    'temp': 24,
    'humidity': 80,
    'rain_forecast': 75,
    'days_since_last_water': 2,
    'hour': 8
})

print(f"Action: {result['action']}")
print(f"Should Irrigate: {result['should_irrigate']}")
print(f"Urgency: {result['urgency']}")
print(f"\n🇹🇳 Reason (Tunisian): {result.get('reason_tn', result.get('reason', ''))}")
print(f"📊 Reason (English): {result.get('reason_en', result.get('reason', ''))}")
if 'advice_tn' in result:
    print(f"💡 Advice (Tunisian): {result['advice_tn']}")
print(f"Confidence: {result['confidence']:.0%}")

# Test Case 4: CRITICAL - Very dry
print("\n" + "="*70)
print("TEST 4: عاجل! التربة ناشفة برشة (CRITICAL - Very dry)")
print("="*70)

result = predictor.predict({
    'moisture': 35,
    'temp': 36,
    'humidity': 45,
    'rain_forecast': 0,
    'days_since_last_water': 4,
    'hour': 15
})

print(f"Action: {result['action']}")
print(f"Should Irrigate: {result['should_irrigate']}")
print(f"Urgency: {result['urgency']}")
print(f"Water: {result.get('water_liters', 0):.1f} L")
print(f"\n🇹🇳 Reason (Tunisian): {result.get('reason_tn', result.get('reason', ''))}")
print(f"📊 Reason (English): {result.get('reason_en', result.get('reason', ''))}")
if 'advice_tn' in result:
    print(f"💡 Advice (Tunisian): {result['advice_tn']}")
print(f"Confidence: {result['confidence']:.0%}")

# Test Case 5: Weekly Prediction
print("\n" + "="*70)
print("TEST 5: توقعات الجمعة (Weekly Prediction)")
print("="*70)

current_data = {'moisture': 58}
weather_forecast = [
    {'temp': 28, 'humidity': 60, 'rain_prob': 10},
    {'temp': 30, 'humidity': 55, 'rain_prob': 5},
    {'temp': 32, 'humidity': 50, 'rain_prob': 0},
    {'temp': 29, 'humidity': 65, 'rain_prob': 40},
    {'temp': 26, 'humidity': 70, 'rain_prob': 80},
    {'temp': 27, 'humidity': 68, 'rain_prob': 20},
    {'temp': 31, 'humidity': 52, 'rain_prob': 5}
]

predictions = predictor.predict_week(current_data, weather_forecast)

print("\n📅 7-Day Forecast:")
print("-" * 70)
for pred in predictions:
    print(f"\n{pred['day_tn']} ({pred['date']}):")
    print(f"  Action: {pred['action_tn']}")
    print(f"  🇹🇳 {pred['reason_tn']}")
    print(f"  Moisture: {pred['moisture_forecast']}% | Temp: {pred['temp_forecast']}°C | Rain: {pred['rain_prob']}%")

total_water = sum(p['water_liters'] for p in predictions)
irrigation_days = sum(1 for p in predictions if p['action'] in ['IRRIGATE', 'IRRIGATE_NOW'])

print("\n" + "-" * 70)
print(f"📊 Summary:")
print(f"  Irrigation Days: {irrigation_days}/7")
print(f"  Total Water: {total_water:.0f} L")
print(f"  Average per irrigation: {total_water/irrigation_days if irrigation_days > 0 else 0:.0f} L")

print("\n" + "="*70)
print("✅ All tests completed!")
print("="*70)
print("\n🎯 Key Features Demonstrated:")
print("  ✅ Tunisian dialect responses")
print("  ✅ Smart decision-making (rule-based)")
print("  ✅ Weather integration")
print("  ✅ Safety checks (critical moisture)")
print("  ✅ Optimal timing (morning/evening)")
print("  ✅ Weekly predictions")
print("  ✅ Water amount calculations")
print("  ✅ Confidence scores")
print("\n🏆 Ready for hackathon demo!")
