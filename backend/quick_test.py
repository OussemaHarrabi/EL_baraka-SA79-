"""Quick test of the predictor"""
import sys
sys.path.insert(0, 'd:/oussema/HACKATHONS/Wiempower/windsurf_version/backend')

from services.simple_predictor import SimplePredictor

predictor = SimplePredictor()

print("="*70)
print("TESTING SIMPLE PREDICTOR - TUNISIAN DIALECT")
print("="*70)

# Test 1: Dry soil, hot weather
print("\nTEST 1: Dry soil, hot weather")
print("-"*70)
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
print(f"Water: {result.get('water_liters', 0):.1f} L")
print(f"Duration: {result.get('duration_minutes', 0)} min")
print(f"Optimal Time: {result.get('optimal_time_tn', 'N/A')}")
print(f"\nTunisian: {result.get('reason_tn', '')}")
print(f"English: {result.get('reason_en', '')}")
if 'advice_tn' in result:
    print(f"Advice: {result['advice_tn']}")
print(f"Confidence: {result['confidence']:.0%}")

# Test 2: Rain expected
print("\n" + "="*70)
print("TEST 2: Rain expected")
print("-"*70)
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
print(f"\nTunisian: {result.get('reason_tn', '')}")
print(f"English: {result.get('reason_en', '')}")
if 'advice_tn' in result:
    print(f"Advice: {result['advice_tn']}")
print(f"Confidence: {result['confidence']:.0%}")

# Test 3: CRITICAL
print("\n" + "="*70)
print("TEST 3: CRITICAL - Very dry")
print("-"*70)
result = predictor.predict({
    'moisture': 35,
    'temp': 36,
    'humidity': 45,
    'rain_forecast': 0,
    'days_since_last_water': 4,
    'hour': 15
})

print(f"Action: {result['action']}")
print(f"Urgency: {result['urgency']}")
print(f"Water: {result.get('water_liters', 0):.1f} L")
print(f"\nTunisian: {result.get('reason_tn', '')}")
print(f"English: {result.get('reason_en', '')}")
if 'advice_tn' in result:
    print(f"Advice: {result['advice_tn']}")
print(f"Confidence: {result['confidence']:.0%}")

print("\n" + "="*70)
print("TESTS COMPLETED!")
print("="*70)
