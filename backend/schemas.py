from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

# Sensor Schemas
class SensorReadingCreate(BaseModel):
    node_id: str
    moisture_percent: Optional[float] = None
    temperature_celsius: Optional[float] = None
    salinity_ec: Optional[float] = None
    light_lux: Optional[float] = None
    flow_rate_lpm: Optional[float] = None
    total_volume_liters: Optional[float] = None
    battery_voltage: Optional[float] = None
    signal_strength_dbm: Optional[int] = None

class SensorReadingResponse(BaseModel):
    id: int
    timestamp: datetime
    node_id: str
    moisture_percent: Optional[float]
    temperature_celsius: Optional[float]
    salinity_ec: Optional[float]
    light_lux: Optional[float]
    
    class Config:
        from_attributes = True

# Irrigation Schemas
class IrrigationDecisionResponse(BaseModel):
    action: str  # "IRRIGATE", "WAIT", "SKIP"
    reason: str
    water_amount_liters: float
    duration_minutes: int
    confidence: float
    auto_execute: bool
    scheduled_time: str
    ml_used: bool = False
    rule_override: bool = False
    rule_triggered: Optional[str] = None

class IrrigationStartRequest(BaseModel):
    duration_minutes: int = Field(..., gt=0, le=120)
    water_liters: float = Field(..., gt=0, le=1000)
    trigger_type: str = Field(default="manual")  # "manual", "auto", "emergency"
    user_id: str = Field(default="mabrouka")

class IrrigationEventResponse(BaseModel):
    id: int
    start_time: datetime
    end_time: Optional[datetime]
    planned_duration_min: int
    planned_volume_liters: float
    actual_duration_min: Optional[int]
    actual_volume_liters: Optional[float]
    trigger_type: str
    status: str
    decision_reason: str
    
    class Config:
        from_attributes = True

# Dashboard Schemas
class DashboardCurrentResponse(BaseModel):
    soilMoisture: float
    status: str  # "very_dry", "dry", "good", "wet"
    pumpStatus: str  # "on", "off", "error"
    lastWatered: Optional[str]
    temperature: float
    weatherForecast: dict
    fieldName: str

class MonitorDataResponse(BaseModel):
    moistureHistory: List[dict]
    waterUsage: List[dict]
    stats: dict
    currentConditions: dict

# Weather Schemas
class WeatherForecastResponse(BaseModel):
    tomorrow: dict
    next_3_days: List[dict]

# Activity Schemas
class ActivityLogItem(BaseModel):
    id: int
    type: str
    title: str
    timestamp: str
    details: str
    icon: str
    color: str

# Settings Schemas
class SettingsResponse(BaseModel):
    notifications: dict
    farmDetails: dict
    thresholds: dict
    system: dict
    app: dict

class SettingsUpdateRequest(BaseModel):
    notifications: Optional[dict] = None
    farmDetails: Optional[dict] = None
    thresholds: Optional[dict] = None
    system: Optional[dict] = None
