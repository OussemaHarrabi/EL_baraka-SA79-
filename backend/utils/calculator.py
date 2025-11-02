import math
from datetime import datetime

def calculate_et0(temp: float, humidity: float, wind_speed: float, solar_radiation: float = None) -> float:
    """
    Calculate reference evapotranspiration (ET0) using simplified Penman-Monteith equation
    
    Args:
        temp: Temperature in Celsius
        humidity: Relative humidity in %
        wind_speed: Wind speed in km/h
        solar_radiation: Solar radiation in MJ/m²/day (optional)
    
    Returns:
        ET0 in mm/day
    """
    # Simplified calculation for demo
    # In production, use full FAO-56 Penman-Monteith equation
    
    # Convert wind speed from km/h to m/s
    wind_ms = wind_speed / 3.6
    
    # Saturation vapor pressure (kPa)
    es = 0.6108 * math.exp((17.27 * temp) / (temp + 237.3))
    
    # Actual vapor pressure (kPa)
    ea = es * (humidity / 100)
    
    # Vapor pressure deficit
    vpd = es - ea
    
    # Simplified ET0 (mm/day)
    # This is a rough approximation
    et0 = 0.0023 * (temp + 17.8) * math.sqrt(vpd) * (1 + 0.54 * wind_ms)
    
    return round(et0, 2)


def calculate_crop_etc(et0: float, kc: float) -> float:
    """
    Calculate crop evapotranspiration (ETc)
    
    Args:
        et0: Reference evapotranspiration (mm/day)
        kc: Crop coefficient
    
    Returns:
        ETc in mm/day
    """
    return round(et0 * kc, 2)


def calculate_water_volume(
    moisture_deficit_percent: float,
    field_area_m2: float,
    root_depth_cm: float = 30,
    soil_type: str = "loam"
) -> float:
    """
    Calculate water volume needed to reach optimal moisture
    
    Args:
        moisture_deficit_percent: Difference between current and target moisture
        field_area_m2: Field area in square meters
        root_depth_cm: Root zone depth in centimeters
        soil_type: Type of soil (sandy, loam, clay)
    
    Returns:
        Water volume in liters
    """
    # Soil water holding capacity (mm of water per % moisture per meter depth)
    water_capacity = {
        "sandy": 10,   # Sandy soil holds less water
        "loam": 15,    # Loam is medium
        "clay": 20     # Clay holds more water
    }
    
    capacity = water_capacity.get(soil_type, 15)
    
    # Convert root depth to meters
    root_depth_m = root_depth_cm / 100
    
    # Calculate volume (liters)
    # 1 mm of water over 1 m² = 1 liter
    volume_liters = (moisture_deficit_percent * capacity * root_depth_m * field_area_m2)
    
    return round(volume_liters, 2)


def calculate_irrigation_duration(water_volume_liters: float, flow_rate_lpm: float) -> int:
    """
    Calculate irrigation duration in minutes
    
    Args:
        water_volume_liters: Total water needed in liters
        flow_rate_lpm: Flow rate in liters per minute
    
    Returns:
        Duration in minutes
    """
    if flow_rate_lpm <= 0:
        return 0
    
    duration = water_volume_liters / flow_rate_lpm
    return math.ceil(duration)


def get_moisture_status(moisture_percent: float) -> str:
    """
    Get moisture status category
    
    Args:
        moisture_percent: Current moisture percentage
    
    Returns:
        Status string: "very_dry", "dry", "good", "wet"
    """
    if moisture_percent < 30:
        return "very_dry"
    elif moisture_percent < 60:
        return "dry"
    elif moisture_percent < 80:
        return "good"
    else:
        return "wet"


def calculate_field_area_m2(hectares: float) -> float:
    """
    Convert hectares to square meters
    
    Args:
        hectares: Area in hectares
    
    Returns:
        Area in square meters
    """
    return hectares * 10000


def get_season() -> str:
    """
    Get current season based on month
    
    Returns:
        Season name: "winter", "spring", "summer", "fall"
    """
    month = datetime.now().month
    
    if month in [12, 1, 2]:
        return "winter"
    elif month in [3, 4, 5]:
        return "spring"
    elif month in [6, 7, 8]:
        return "summer"
    else:
        return "fall"


def calculate_daily_water_usage(db_session, date=None) -> float:
    """
    Calculate total water used on a specific date
    
    Args:
        db_session: Database session
        date: Date to check (defaults to today)
    
    Returns:
        Total liters used
    """
    from models import IrrigationEvent
    from sqlalchemy import func
    from datetime import date as dt_date
    
    if date is None:
        date = dt_date.today()
    
    total = db_session.query(func.sum(IrrigationEvent.actual_volume_liters))\
        .filter(
            func.date(IrrigationEvent.start_time) == date,
            IrrigationEvent.status == "completed"
        )\
        .scalar()
    
    return total or 0.0
