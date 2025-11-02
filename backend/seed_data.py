"""
Database seeding script for WiEmpower

This script populates the database with initial test data for demonstration.
"""

from datetime import datetime, timedelta
import random
from database import SessionLocal, engine, Base
from models import (
    SensorReading, IrrigationEvent, CropConfiguration,
    UserPreference, Alert
)

def seed_sensor_readings(db, days=7):
    """
    Seed historical sensor readings
    """
    print(f"Seeding sensor readings for last {days} days...")
    
    moisture = 60.0
    count = 0
    
    # Generate readings every 30 minutes for the past N days
    start_time = datetime.utcnow() - timedelta(days=days)
    current_time = start_time
    
    while current_time < datetime.utcnow():
        # Simulate moisture decrease over time
        moisture -= random.uniform(0.1, 0.5)
        
        # Simulate occasional rain
        if random.random() < 0.05:
            moisture += random.uniform(5, 15)
        
        # Clamp moisture
        moisture = max(30, min(80, moisture))
        
        # Temperature varies by time of day
        hour = current_time.hour
        base_temp = 25
        temp_variation = 5 * (1 - abs(hour - 14) / 12)
        temperature = base_temp + temp_variation + random.uniform(-2, 2)
        
        reading = SensorReading(
            timestamp=current_time,
            node_id="soil_1",
            moisture_percent=round(moisture, 2),
            temperature_celsius=round(temperature, 2),
            salinity_ec=round(random.uniform(0.5, 2.0), 2),
            light_lux=random.randint(10000, 50000) if 6 <= hour <= 18 else random.randint(0, 1000),
            battery_voltage=round(random.uniform(3.6, 4.2), 2),
            signal_strength_dbm=random.randint(-90, -60)
        )
        
        db.add(reading)
        count += 1
        
        # Move to next reading (30 minutes)
        current_time += timedelta(minutes=30)
        
        # Commit in batches
        if count % 100 == 0:
            db.commit()
    
    db.commit()
    print(f"✅ Created {count} sensor readings")

def seed_irrigation_events(db, count=10):
    """
    Seed historical irrigation events
    """
    print(f"Seeding {count} irrigation events...")
    
    for i in range(count):
        days_ago = random.randint(0, 30)
        start_time = datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23))
        duration = random.randint(15, 45)
        end_time = start_time + timedelta(minutes=duration)
        water_volume = duration * 7  # 7 L/min flow rate
        
        event = IrrigationEvent(
            start_time=start_time,
            end_time=end_time,
            planned_duration_min=duration,
            planned_volume_liters=water_volume,
            actual_duration_min=duration,
            actual_volume_liters=water_volume,
            trigger_type=random.choice(["manual", "auto", "manual"]),
            ai_confidence=random.uniform(0.7, 0.95),
            decision_reason=f"Soil moisture below optimal range",
            user_approved=True,
            user_id="mabrouka",
            status="completed"
        )
        
        db.add(event)
    
    db.commit()
    print(f"✅ Created {count} irrigation events")

def seed_alerts(db, count=5):
    """
    Seed sample alerts
    """
    print(f"Seeding {count} alerts...")
    
    alert_types = [
        ("low_moisture", "warning", "Soil moisture dropped below 35%"),
        ("pump_error", "critical", "Pump failed to start"),
        ("sensor_offline", "warning", "Soil sensor not responding"),
        ("high_temperature", "info", "Temperature exceeded 35°C"),
        ("daily_summary", "info", "Daily irrigation summary")
    ]
    
    for i in range(count):
        alert_type, severity, message = random.choice(alert_types)
        days_ago = random.randint(0, 7)
        
        alert = Alert(
            timestamp=datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23)),
            alert_type=alert_type,
            severity=severity,
            message=message,
            resolved=random.choice([True, False])
        )
        
        db.add(alert)
    
    db.commit()
    print(f"✅ Created {count} alerts")

def main():
    """
    Main seeding function
    """
    print("="*60)
    print("WiEmpower Database Seeding")
    print("="*60 + "\n")
    
    # Create tables
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created\n")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Check if data already exists
        existing_readings = db.query(SensorReading).count()
        if existing_readings > 0:
            print(f"⚠️  Database already contains {existing_readings} sensor readings")
            response = input("Clear existing data and reseed? (y/n): ")
            if response.lower() == 'y':
                print("\nClearing existing data...")
                db.query(SensorReading).delete()
                db.query(IrrigationEvent).delete()
                db.query(Alert).delete()
                db.commit()
                print("✅ Data cleared\n")
            else:
                print("Seeding cancelled")
                return
        
        # Seed crop configurations
        print("Seeding crop configurations...")
        existing_crops = db.query(CropConfiguration).count()
        if existing_crops == 0:
            crops = [
                CropConfiguration(
                    crop_name="tomatoes",
                    optimal_moisture_min=50,
                    optimal_moisture_max=70,
                    critical_moisture_threshold=40,
                    kc_initial=0.6,
                    kc_mid=1.15,
                    kc_late=0.8,
                    initial_stage_days=30,
                    development_stage_days=40,
                    mid_stage_days=45,
                    late_stage_days=30,
                    soil_type="loam"
                ),
                CropConfiguration(
                    crop_name="onions",
                    optimal_moisture_min=45,
                    optimal_moisture_max=65,
                    critical_moisture_threshold=35,
                    kc_initial=0.5,
                    kc_mid=1.05,
                    kc_late=0.75,
                    initial_stage_days=25,
                    development_stage_days=35,
                    mid_stage_days=50,
                    late_stage_days=40,
                    soil_type="loam"
                ),
                CropConfiguration(
                    crop_name="mint",
                    optimal_moisture_min=60,
                    optimal_moisture_max=80,
                    critical_moisture_threshold=50,
                    kc_initial=0.6,
                    kc_mid=1.1,
                    kc_late=1.0,
                    initial_stage_days=20,
                    development_stage_days=30,
                    mid_stage_days=40,
                    late_stage_days=25,
                    soil_type="loam"
                )
            ]
            for crop in crops:
                db.add(crop)
            db.commit()
            print("✅ Created crop configurations\n")
        else:
            print("✅ Crop configurations already exist\n")
        
        # Seed user preferences
        print("Seeding user preferences...")
        existing_user = db.query(UserPreference).filter(UserPreference.user_id == "mabrouka").first()
        if not existing_user:
            pref = UserPreference(
                user_id="mabrouka",
                auto_irrigation_enabled=False,
                require_approval=True,
                notify_on_irrigation=True,
                notify_on_alert=True,
                notification_method="app",
                phone_number="+216 96 749 579",
                max_daily_water_liters=500,
                min_pump_interval_minutes=30,
                field_name="My Tomato Field",
                crop_type="tomatoes",
                field_size_hectares=0.5,
                location="Zaghouan, Tunisia"
            )
            db.add(pref)
            db.commit()
            print("✅ Created user preferences\n")
        else:
            print("✅ User preferences already exist\n")
        
        # Seed sensor readings
        seed_sensor_readings(db, days=7)
        
        # Seed irrigation events
        seed_irrigation_events(db, count=15)
        
        # Seed alerts
        seed_alerts(db, count=8)
        
        print("\n" + "="*60)
        print("✅ Database seeding completed successfully!")
        print("="*60)
        
        # Print summary
        print("\nDatabase Summary:")
        print(f"  Sensor Readings: {db.query(SensorReading).count()}")
        print(f"  Irrigation Events: {db.query(IrrigationEvent).count()}")
        print(f"  Crop Configs: {db.query(CropConfiguration).count()}")
        print(f"  User Preferences: {db.query(UserPreference).count()}")
        print(f"  Alerts: {db.query(Alert).count()}")
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
