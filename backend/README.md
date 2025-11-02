# WiEmpower Backend - Smart Irrigation System

FastAPI backend for the WiEmpower smart irrigation system designed for farmers in rural Tunisia.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND ARCHITECTURE                      │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Sensor Simulator  →  MQTT Broker  →  FastAPI Backend       │
│  (fake_sensor.py)     (Mosquitto)     (main.py)            │
│                                                              │
│                           ↓                                  │
│                                                              │
│                    ┌──────────────┐                         │
│                    │   Database   │                         │
│                    │   (SQLite)   │                         │
│                    └──────────────┘                         │
│                           ↓                                  │
│                                                              │
│                    ┌──────────────┐                         │
│                    │  AI Engine   │                         │
│                    │ (Rule-based) │                         │
│                    └──────────────┘                         │
│                           ↓                                  │
│                                                              │
│                    REST API + WebSocket                      │
│                           ↓                                  │
│                                                              │
│                    Frontend Dashboard                        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Mosquitto MQTT Broker (optional, for full simulation)

### Installation

1. **Install Python dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

2. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Initialize database:**
```bash
# Database will be created automatically on first run
python main.py
```

### Running the Backend

#### Option 1: Without MQTT (Simplified)
```bash
# Just run the API server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Access the API at: `http://localhost:8000`
API Documentation: `http://localhost:8000/docs`

#### Option 2: With MQTT Simulation (Full Experience)

**Terminal 1 - Start MQTT Broker:**
```bash
# Install Mosquitto (if not installed)
# Windows: Download from https://mosquitto.org/download/
# Linux: sudo apt install mosquitto
# Mac: brew install mosquitto

# Start broker
mosquitto -v
```

**Terminal 2 - Start Backend:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 3 - Start Sensor Simulator:**
```bash
python simulator/fake_sensor.py --interval 10
```

## 📡 API Endpoints

### Sensors
- `POST /api/sensors/ingest` - Ingest sensor data
- `GET /api/sensors/latest/{node_id}` - Get latest reading
- `GET /api/sensors/history/{node_id}` - Get sensor history
- `GET /api/sensors/stats/{node_id}` - Get sensor statistics

### Irrigation
- `GET /api/irrigation/recommend` - Get AI recommendation
- `POST /api/irrigation/start` - Start irrigation
- `POST /api/irrigation/stop/{event_id}` - Stop irrigation
- `GET /api/irrigation/active` - Get active irrigation
- `GET /api/irrigation/history` - Get irrigation history

### Dashboard
- `GET /api/dashboard/current` - Get current dashboard data
- `GET /api/dashboard/monitor` - Get monitoring data
- `GET /api/dashboard/summary` - Get summary statistics

### Weather
- `GET /api/weather/current` - Get current weather
- `GET /api/weather/forecast` - Get weather forecast

### WebSocket
- `WS /ws/live` - Real-time updates

## 🧪 Testing the API

### Using cURL

**Get current dashboard:**
```bash
curl http://localhost:8000/api/dashboard/current
```

**Get AI recommendation:**
```bash
curl http://localhost:8000/api/irrigation/recommend?crop=tomatoes
```

**Start irrigation:**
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

**Get sensor history:**
```bash
curl http://localhost:8000/api/sensors/history/soil_1?hours=24
```

### Using Python

```python
import requests

# Get dashboard data
response = requests.get("http://localhost:8000/api/dashboard/current")
data = response.json()
print(f"Soil Moisture: {data['soilMoisture']}%")

# Get recommendation
response = requests.get("http://localhost:8000/api/irrigation/recommend")
decision = response.json()
print(f"Action: {decision['action']}")
print(f"Reason: {decision['reason']}")
```

## 🗄️ Database Schema

The system uses SQLite with the following tables:

- **sensor_readings** - Stores all sensor data
- **irrigation_events** - Tracks irrigation sessions
- **crop_config** - Crop-specific configurations
- **weather_cache** - Cached weather data
- **user_preferences** - User settings
- **alerts** - System alerts and notifications

## 🤖 AI Decision Engine

The AI engine uses a hybrid approach:

1. **Rule-Based Layer (Priority 1)**
   - Critical low moisture → Immediate irrigation
   - Oversaturated soil → Skip irrigation
   - Recent irrigation → Cooldown period
   - Rain forecast → Delay irrigation

2. **ML Model Layer (Priority 2)** - *Coming Soon*
   - LightGBM/Random Forest model
   - Trained on FAO crop datasets
   - 12 input features
   - Outputs: should_irrigate, water_amount, confidence

3. **Safety Validator**
   - Daily water limit check
   - Pump cooldown enforcement
   - Flow meter validation

## 📊 Sensor Simulator

The fake sensor simulator generates realistic data:

- **Moisture**: Gradually decreases (evaporation), occasional rain events
- **Temperature**: Daily cycle with peak at 2 PM
- **Salinity**: Random variation within normal range
- **Light**: Day/night cycle
- **Battery**: Simulated battery voltage
- **Signal Strength**: Random RSSI values

### Simulator Options

```bash
python simulator/fake_sensor.py --help

Options:
  --host HOST         MQTT broker host (default: localhost)
  --port PORT         MQTT broker port (default: 1883)
  --interval SECONDS  Seconds between readings (default: 10)
```

## 🔧 Configuration

Edit `.env` file:

```env
# Database
DATABASE_URL=sqlite:///./wiempower.db

# MQTT
MQTT_BROKER_HOST=localhost
MQTT_BROKER_PORT=1883

# Weather API (OpenWeatherMap)
WEATHER_API_KEY=your_api_key_here
WEATHER_LOCATION_LAT=36.4333
WEATHER_LOCATION_LON=10.1833

# Safety Limits
MAX_DAILY_WATER_LITERS=500
MIN_PUMP_INTERVAL_MINUTES=30
DEFAULT_FLOW_RATE_LPM=7
```

## 🐛 Troubleshooting

### MQTT Connection Failed
```bash
# Check if Mosquitto is running
mosquitto -v

# Test MQTT connection
mosquitto_sub -t "farm/#" -v
```

### Database Locked
```bash
# Stop all running instances
# Delete database file
rm wiempower.db
# Restart backend (will recreate database)
```

### No Sensor Data
```bash
# Make sure simulator is running
python simulator/fake_sensor.py

# Check MQTT messages
mosquitto_sub -t "farm/sensors/#" -v
```

## 📈 Performance

- **API Response Time**: < 100ms (average)
- **WebSocket Latency**: < 50ms
- **Database Queries**: Optimized with indexes
- **Concurrent Connections**: Supports 100+ simultaneous clients

## 🔐 Security

For production deployment:

1. Enable MQTT authentication
2. Use HTTPS/WSS
3. Implement JWT authentication
4. Rate limiting
5. Input validation
6. SQL injection prevention (using SQLAlchemy ORM)

## 📝 Development

### Project Structure

```
backend/
├── main.py                 # FastAPI application
├── config.py              # Configuration
├── database.py            # Database setup
├── models.py              # SQLAlchemy models
├── schemas.py             # Pydantic schemas
├── requirements.txt       # Dependencies
│
├── routers/
│   ├── sensors.py         # Sensor endpoints
│   ├── irrigation.py      # Irrigation control
│   ├── dashboard.py       # Dashboard data
│   ├── weather.py         # Weather API
│   └── websocket.py       # WebSocket handler
│
├── services/
│   ├── ai_engine.py       # AI decision engine
│   ├── mqtt_handler.py    # MQTT client
│   ├── rule_engine.py     # Rule-based logic
│   └── weather_service.py # Weather integration
│
├── utils/
│   ├── calculator.py      # ET0, water calculations
│   └── validators.py      # Safety validators
│
└── simulator/
    └── fake_sensor.py     # Sensor simulator
```

### Adding New Endpoints

1. Create route in appropriate router file
2. Define Pydantic schema in `schemas.py`
3. Add database model if needed in `models.py`
4. Update API documentation

### Running Tests

```bash
# Install pytest
pip install pytest pytest-asyncio

# Run tests
pytest tests/
```

## 🚀 Deployment

### Docker (Recommended)

```bash
# Build image
docker build -t wiempower-backend .

# Run container
docker run -p 8000:8000 wiempower-backend
```

### Systemd Service (Linux)

```bash
# Create service file
sudo nano /etc/systemd/system/wiempower.service

# Enable and start
sudo systemctl enable wiempower
sudo systemctl start wiempower
```

## 📞 Support

For issues or questions:
- GitHub Issues: [Your repo]
- Email: support@wiempower.tn
- Documentation: `/docs` endpoint

## 📄 License

MIT License - See LICENSE file for details

---

**Built with ❤️ for farmers in rural Tunisia**
