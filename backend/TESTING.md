# WiEmpower Backend - Testing Guide

Complete guide for testing the backend API.

## 🚀 Quick Start Testing

### 1. Start the Backend

```bash
# Option A: Simple start
python run.py

# Option B: Manual start
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Seed Test Data

```bash
python seed_data.py
```

### 3. Start Sensor Simulator (Optional)

```bash
python simulator/fake_sensor.py --interval 10
```

## 📋 Test Scenarios

### Scenario 1: Complete Irrigation Cycle

**Step 1: Check Current Status**
```bash
curl http://localhost:8000/api/dashboard/current
```

Expected Response:
```json
{
  "soilMoisture": 45.2,
  "status": "dry",
  "pumpStatus": "off",
  "lastWatered": "2025-11-01T14:30:00Z",
  "temperature": 28.5,
  "weatherForecast": {...},
  "fieldName": "My Tomato Field"
}
```

**Step 2: Get AI Recommendation**
```bash
curl http://localhost:8000/api/irrigation/recommend?crop=tomatoes
```

Expected Response:
```json
{
  "action": "IRRIGATE",
  "reason": "Soil moisture at 45% (target: 60%)",
  "water_amount_liters": 140,
  "duration_minutes": 20,
  "confidence": 0.85,
  "auto_execute": false,
  "scheduled_time": "2025-11-01T18:30:00Z",
  "ml_used": false,
  "rule_override": false
}
```

**Step 3: Start Irrigation**
```bash
curl -X POST http://localhost:8000/api/irrigation/start \
  -H "Content-Type: application/json" \
  -d '{
    "duration_minutes": 20,
    "water_liters": 140,
    "trigger_type": "manual",
    "user_id": "mabrouka"
  }'
```

Expected Response:
```json
{
  "status": "started",
  "event_id": 1,
  "message": "Irrigation started for 20 minutes",
  "estimated_completion": 1730483400
}
```

**Step 4: Check Active Irrigation**
```bash
curl http://localhost:8000/api/irrigation/active
```

Expected Response:
```json
{
  "status": "active",
  "event_id": 1,
  "start_time": "2025-11-01T18:30:00Z",
  "planned_duration_min": 20,
  "elapsed_min": 5,
  "progress_percent": 25.0,
  "trigger_type": "manual"
}
```

**Step 5: Stop Irrigation (Emergency)**
```bash
curl -X POST http://localhost:8000/api/irrigation/stop/1
```

Expected Response:
```json
{
  "status": "stopped",
  "event_id": 1,
  "actual_duration_min": 5
}
```

### Scenario 2: Sensor Data Flow

**Step 1: Simulate Sensor Reading**
```bash
curl -X POST http://localhost:8000/api/sensors/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "node_id": "soil_1",
    "moisture_percent": 42.5,
    "temperature_celsius": 26.3,
    "salinity_ec": 1.2,
    "light_lux": 35000,
    "battery_voltage": 3.8,
    "signal_strength_dbm": -72
  }'
```

**Step 2: Get Latest Reading**
```bash
curl http://localhost:8000/api/sensors/latest/soil_1
```

**Step 3: Get Sensor History**
```bash
curl http://localhost:8000/api/sensors/history/soil_1?hours=24
```

**Step 4: Get Sensor Statistics**
```bash
curl http://localhost:8000/api/sensors/stats/soil_1?hours=24
```

### Scenario 3: Monitor Dashboard Data

**Get Monitoring Data (Today)**
```bash
curl http://localhost:8000/api/dashboard/monitor?period=today
```

**Get Monitoring Data (7 Days)**
```bash
curl http://localhost:8000/api/dashboard/monitor?period=7days
```

**Get Summary Statistics**
```bash
curl http://localhost:8000/api/dashboard/summary
```

### Scenario 4: Weather Integration

**Get Current Weather**
```bash
curl http://localhost:8000/api/weather/current
```

**Get 3-Day Forecast**
```bash
curl http://localhost:8000/api/weather/forecast?days=3
```

### Scenario 5: Safety Validations

**Test 1: Exceed Daily Limit**
```bash
# Try to irrigate with too much water
curl -X POST http://localhost:8000/api/irrigation/start \
  -H "Content-Type: application/json" \
  -d '{
    "duration_minutes": 120,
    "water_liters": 1000,
    "trigger_type": "manual",
    "user_id": "mabrouka"
  }'
```

Expected: 400 Bad Request - "Daily limit exceeded"

**Test 2: Pump Cooldown**
```bash
# Start irrigation
curl -X POST http://localhost:8000/api/irrigation/start \
  -H "Content-Type: application/json" \
  -d '{"duration_minutes": 1, "water_liters": 7, "trigger_type": "manual", "user_id": "mabrouka"}'

# Wait 1 minute, then try again immediately
curl -X POST http://localhost:8000/api/irrigation/start \
  -H "Content-Type: application/json" \
  -d '{"duration_minutes": 1, "water_liters": 7, "trigger_type": "manual", "user_id": "mabrouka"}'
```

Expected: 400 Bad Request - "Pump cooldown: wait X more minutes"

**Test 3: Already Active**
```bash
# Start irrigation
curl -X POST http://localhost:8000/api/irrigation/start \
  -H "Content-Type: application/json" \
  -d '{"duration_minutes": 20, "water_liters": 140, "trigger_type": "manual", "user_id": "mabrouka"}'

# Try to start another while first is active
curl -X POST http://localhost:8000/api/irrigation/start \
  -H "Content-Type: application/json" \
  -d '{"duration_minutes": 10, "water_liters": 70, "trigger_type": "manual", "user_id": "mabrouka"}'
```

Expected: 400 Bad Request - "Irrigation already in progress"

## 🧪 Python Testing Script

Save as `test_api.py`:

```python
import requests
import time
import json

BASE_URL = "http://localhost:8000"

def test_complete_flow():
    """Test complete irrigation flow"""
    print("="*60)
    print("Testing Complete Irrigation Flow")
    print("="*60 + "\n")
    
    # 1. Get current status
    print("1. Getting current status...")
    response = requests.get(f"{BASE_URL}/api/dashboard/current")
    data = response.json()
    print(f"   Soil Moisture: {data['soilMoisture']}%")
    print(f"   Status: {data['status']}")
    print(f"   Pump: {data['pumpStatus']}\n")
    
    # 2. Get recommendation
    print("2. Getting AI recommendation...")
    response = requests.get(f"{BASE_URL}/api/irrigation/recommend?crop=tomatoes")
    decision = response.json()
    print(f"   Action: {decision['action']}")
    print(f"   Reason: {decision['reason']}")
    print(f"   Water: {decision['water_amount_liters']}L")
    print(f"   Duration: {decision['duration_minutes']} min\n")
    
    if decision['action'] == 'IRRIGATE':
        # 3. Start irrigation
        print("3. Starting irrigation...")
        response = requests.post(
            f"{BASE_URL}/api/irrigation/start",
            json={
                "duration_minutes": decision['duration_minutes'],
                "water_liters": decision['water_amount_liters'],
                "trigger_type": "auto",
                "user_id": "mabrouka"
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            event_id = result['event_id']
            print(f"   ✅ Started! Event ID: {event_id}\n")
            
            # 4. Monitor progress
            print("4. Monitoring progress...")
            for i in range(3):
                time.sleep(2)
                response = requests.get(f"{BASE_URL}/api/irrigation/active")
                if response.status_code == 200:
                    status = response.json()
                    if status['status'] == 'active':
                        print(f"   Progress: {status['progress_percent']:.1f}%")
            
            # 5. Stop irrigation
            print("\n5. Stopping irrigation...")
            response = requests.post(f"{BASE_URL}/api/irrigation/stop/{event_id}")
            if response.status_code == 200:
                print("   ✅ Stopped successfully\n")
        else:
            print(f"   ❌ Failed: {response.json()}\n")
    
    print("="*60)
    print("Test completed!")
    print("="*60)

if __name__ == "__main__":
    test_complete_flow()
```

Run with:
```bash
python test_api.py
```

## 🔌 WebSocket Testing

### Using Python

```python
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/ws/live"
    
    async with websockets.connect(uri) as websocket:
        print("Connected to WebSocket")
        
        # Send a test message
        await websocket.send("Hello from client")
        
        # Receive messages
        while True:
            message = await websocket.recv()
            data = json.loads(message)
            print(f"Received: {data}")

asyncio.run(test_websocket())
```

### Using Browser Console

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/live');

ws.onopen = () => {
    console.log('Connected to WebSocket');
    ws.send('Hello from browser');
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
};

ws.onerror = (error) => {
    console.error('WebSocket error:', error);
};
```

## 📊 Load Testing

Using Apache Bench:

```bash
# Test dashboard endpoint
ab -n 1000 -c 10 http://localhost:8000/api/dashboard/current

# Test sensor ingestion
ab -n 1000 -c 10 -p sensor_data.json -T application/json \
   http://localhost:8000/api/sensors/ingest
```

## ✅ Expected Results

### Healthy System
- API response time < 100ms
- No database errors
- MQTT connected (if broker running)
- All safety validations working
- WebSocket connections stable

### Common Issues
- **504 Gateway Timeout**: Backend not running
- **404 Not Found**: Wrong endpoint URL
- **400 Bad Request**: Validation failed (check error message)
- **500 Internal Server Error**: Check backend logs

## 🐛 Debugging

### Enable Debug Logging

Edit `.env`:
```env
DEBUG=True
```

### View Logs

```bash
# Backend logs
tail -f backend.log

# MQTT logs
mosquitto -v
```

### Database Inspection

```bash
# Install SQLite browser
sqlite3 wiempower.db

# List tables
.tables

# Query data
SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT 10;
SELECT * FROM irrigation_events ORDER BY start_time DESC LIMIT 5;
```

## 📝 Test Checklist

- [ ] Backend starts without errors
- [ ] Database tables created
- [ ] API documentation accessible at /docs
- [ ] Health check returns healthy
- [ ] Sensor data ingestion works
- [ ] AI recommendation returns valid decision
- [ ] Irrigation start/stop works
- [ ] Safety validations trigger correctly
- [ ] WebSocket connections work
- [ ] Weather API returns data (or fallback)
- [ ] Dashboard data loads correctly
- [ ] Monitor charts have data

---

**Happy Testing! 🧪**
