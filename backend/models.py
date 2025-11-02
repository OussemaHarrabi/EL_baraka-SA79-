from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from database import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    picture = Column(String, nullable=True)  # Google profile picture
    
    # Google OAuth
    google_id = Column(String, unique=True, index=True, nullable=True)
    
    # Profile
    language = Column(String, default="tn")  # tn (Tunisian Arabic)
    timezone = Column(String, default="Africa/Tunis")
    
    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=True)  # Auto-verified with Google
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    preferences = relationship("UserPreference", back_populates="user", uselist=False)
    crops = relationship("Crop", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    insights = relationship("Insight", back_populates="user")

class SensorReading(Base):
    __tablename__ = "sensor_readings"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    node_id = Column(String, index=True)  # "soil_1", "flow_1"
    
    # Soil metrics
    moisture_percent = Column(Float)
    temperature_celsius = Column(Float)
    salinity_ec = Column(Float, nullable=True)  # Electrical conductivity
    light_lux = Column(Float, nullable=True)
    
    # Flow metrics
    flow_rate_lpm = Column(Float, nullable=True)  # Liters per minute
    total_volume_liters = Column(Float, nullable=True)
    
    # Metadata
    battery_voltage = Column(Float, nullable=True)
    signal_strength_dbm = Column(Integer, nullable=True)


class IrrigationEvent(Base):
    __tablename__ = "irrigation_events"
    
    id = Column(Integer, primary_key=True, index=True)
    start_time = Column(DateTime, index=True)
    end_time = Column(DateTime, nullable=True)
    
    # Planning
    planned_duration_min = Column(Integer)
    planned_volume_liters = Column(Float)
    
    # Actual
    actual_duration_min = Column(Integer, nullable=True)
    actual_volume_liters = Column(Float, nullable=True)
    
    # Decision context
    trigger_type = Column(String)  # "manual", "auto", "emergency"
    ai_confidence = Column(Float, nullable=True)
    decision_reason = Column(Text)
    
    # User interaction
    user_approved = Column(Boolean, default=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    # Status
    status = Column(String)  # "planned", "active", "completed", "failed"
    error_message = Column(String, nullable=True)


class CropConfiguration(Base):
    __tablename__ = "crop_config"
    
    id = Column(Integer, primary_key=True, index=True)
    crop_name = Column(String, unique=True, index=True)  # "tomato", "mint", "onion"
    
    # Water requirements
    optimal_moisture_min = Column(Float)  # 50%
    optimal_moisture_max = Column(Float)  # 70%
    critical_moisture_threshold = Column(Float)  # 40%
    
    # Crop coefficients (FAO-56)
    kc_initial = Column(Float)  # Initial growth stage
    kc_mid = Column(Float)     # Mid-season
    kc_late = Column(Float)    # Late season
    
    # Growth stages (days)
    initial_stage_days = Column(Integer)
    development_stage_days = Column(Integer)
    mid_stage_days = Column(Integer)
    late_stage_days = Column(Integer)
    
    # Soil type
    soil_type = Column(String)  # "sandy", "loam", "clay"


class WeatherCache(Base):
    __tablename__ = "weather_cache"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    forecast_time = Column(DateTime, index=True)
    
    temperature_celsius = Column(Float)
    humidity_percent = Column(Float)
    precipitation_mm = Column(Float)
    wind_speed_kmh = Column(Float)
    et0_calculated = Column(Float, nullable=True)  # Reference evapotranspiration
    
    # Raw API response
    raw_data = Column(Text)  # JSON string


class UserPreference(Base):
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, index=True)
    
    # Relationship
    user = relationship("User", back_populates="preferences")
    
    # Automation settings
    auto_irrigation_enabled = Column(Boolean, default=False)
    require_approval = Column(Boolean, default=True)
    
    # Notification preferences
    notify_on_irrigation = Column(Boolean, default=True)
    notify_on_alert = Column(Boolean, default=True)
    notification_method = Column(String, default="app")  # "sms", "app", "both"
    phone_number = Column(String, nullable=True)
    
    # Safety limits
    max_daily_water_liters = Column(Float, default=500)
    min_pump_interval_minutes = Column(Integer, default=30)
    
    # Farm details
    field_name = Column(String, default="My Tomato Field")
    crop_type = Column(String, default="tomatoes")
    field_size_hectares = Column(Float, default=0.5)
    location = Column(String, default="Zaghouan, Tunisia")


class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    alert_type = Column(String, index=True)  # "low_moisture", "pump_error", "sensor_offline"
    severity = Column(String)  # "info", "warning", "critical"
    message = Column(Text)
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)


class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    
    # Relationship
    user = relationship("User", back_populates="notifications")
    
    # Notification content
    type = Column(String)  # "irrigation_needed", "irrigation_complete", "alert", "insight"
    priority = Column(String, default="medium")  # "low", "medium", "high", "urgent"
    title = Column(String)
    title_ar = Column(String, nullable=True)  # Arabic
    title_tn = Column(String, nullable=True)  # Tunisian dialect
    message = Column(Text)
    message_ar = Column(Text, nullable=True)
    message_tn = Column(Text, nullable=True)
    
    # Status
    read = Column(Boolean, default=False)
    read_at = Column(DateTime, nullable=True)
    
    # Action
    action_type = Column(String, nullable=True)  # "start_irrigation", "view_details", etc.
    action_label = Column(String, nullable=True)
    action_endpoint = Column(String, nullable=True)
    action_data = Column(JSON, nullable=True)


class Crop(Base):
    __tablename__ = "crops"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    
    # Relationship
    user = relationship("User", back_populates="crops")
    
    # Basic info
    name = Column(String)  # "Tomatoes", "Onions", "Mint"
    name_ar = Column(String, nullable=True)
    name_tn = Column(String, nullable=True)
    variety = Column(String, nullable=True)  # "Roma", "Cherry", etc.
    
    # Planting details
    planted_date = Column(DateTime)
    expected_harvest_date = Column(DateTime, nullable=True)
    area_m2 = Column(Float)
    
    # Current status
    growth_stage = Column(String)  # "initial", "development", "mid", "late", "harvest"
    health_status = Column(String, default="good")  # "good", "attention", "poor"
    
    # Sensor assignment
    assigned_sensors = Column(JSON)  # ["soil_1", "soil_2"]
    
    # Metadata
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class IrrigationSchedule(Base):
    __tablename__ = "irrigation_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    crop_id = Column(Integer, ForeignKey("crops.id"), nullable=True)
    
    # Schedule settings
    enabled = Column(Boolean, default=True)
    preferred_times = Column(JSON)  # ["06:00", "18:00"]
    avoid_times = Column(JSON, nullable=True)  # ["12:00-15:00"]
    max_duration_minutes = Column(Integer, default=30)
    
    # Days of week (0=Monday, 6=Sunday)
    active_days = Column(JSON, default=[0, 1, 2, 3, 4, 5, 6])
    
    # Conditions
    min_moisture_trigger = Column(Float, nullable=True)
    max_temperature_trigger = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class WaterUsageLog(Base):
    __tablename__ = "water_usage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    
    # Usage metrics
    total_liters = Column(Float)
    irrigation_count = Column(Integer)
    
    # Cost (Tunisian Dinar)
    cost_tnd = Column(Float, nullable=True)
    
    # Comparison
    manual_estimated_liters = Column(Float, nullable=True)
    savings_liters = Column(Float, nullable=True)
    savings_tnd = Column(Float, nullable=True)
    
    # Environmental
    co2_saved_kg = Column(Float, nullable=True)


class Insight(Base):
    __tablename__ = "insights"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    
    # Relationship
    user = relationship("User", back_populates="insights")
    
    # Insight type
    type = Column(String)  # "anomaly", "recommendation", "achievement", "warning"
    category = Column(String)  # "water_usage", "crop_health", "system", "cost"
    
    # Content
    title = Column(String)
    title_tn = Column(String, nullable=True)
    description = Column(Text)
    description_tn = Column(Text, nullable=True)
    
    # Data
    data = Column(JSON, nullable=True)
    
    # Status
    acknowledged = Column(Boolean, default=False)
    acknowledged_at = Column(DateTime, nullable=True)
