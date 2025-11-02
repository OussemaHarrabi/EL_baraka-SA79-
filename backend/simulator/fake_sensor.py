"""
Fake Sensor Simulator for WiEmpower

This script simulates LoRa sensor nodes sending data via MQTT.
It generates realistic sensor readings for demonstration purposes.

Usage:
    python simulator/fake_sensor.py
"""

import paho.mqtt.client as mqtt
import json
import time
import random
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SensorSimulator:
    """
    Simulates soil moisture and environmental sensors
    """
    
    def __init__(self, broker_host="localhost", broker_port=1883):
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.client = mqtt.Client(client_id="sensor_simulator")
        
        # Simulation state
        self.moisture = 55.0  # Start at 55%
        self.temperature = 25.0
        self.trend = -0.5  # Moisture decreases over time (evaporation)
        
        # Connect callbacks
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
    
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info(f"Connected to MQTT broker at {self.broker_host}:{self.broker_port}")
        else:
            logger.error(f"Connection failed with code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        if rc != 0:
            logger.warning("Unexpected disconnection")
    
    def connect(self):
        """
        Connect to MQTT broker
        """
        try:
            self.client.connect(self.broker_host, self.broker_port, keepalive=60)
            self.client.loop_start()
            logger.info("MQTT client started")
        except Exception as e:
            logger.error(f"Failed to connect: {e}")
            raise
    
    def disconnect(self):
        """
        Disconnect from MQTT broker
        """
        self.client.loop_stop()
        self.client.disconnect()
        logger.info("Disconnected from MQTT broker")
    
    def generate_soil_data(self) -> dict:
        """
        Generate realistic soil sensor data
        
        Simulates:
        - Gradual moisture decrease (evaporation)
        - Temperature variation
        - Occasional rain events
        """
        # Simulate evaporation (moisture decreases)
        self.moisture += self.trend + random.uniform(-0.5, 0.5)
        
        # Clamp moisture between realistic bounds
        self.moisture = max(25, min(85, self.moisture))
        
        # Simulate occasional rain (increases moisture)
        if random.random() < 0.05:  # 5% chance of rain
            rain_amount = random.uniform(5, 15)
            self.moisture += rain_amount
            logger.info(f"🌧️ Rain event! Moisture increased by {rain_amount:.1f}%")
        
        # Temperature variation (daily cycle simulation)
        hour = datetime.now().hour
        base_temp = 25
        temp_variation = 5 * (1 - abs(hour - 14) / 12)  # Peak at 2 PM
        self.temperature = base_temp + temp_variation + random.uniform(-2, 2)
        
        # Generate data packet
        data = {
            "node_id": "soil_1",
            "moisture_percent": round(self.moisture, 2),
            "temperature_celsius": round(self.temperature, 2),
            "salinity_ec": round(random.uniform(0.5, 2.0), 2),
            "light_lux": random.randint(10000, 50000) if 6 <= hour <= 18 else random.randint(0, 1000),
            "battery_voltage": round(random.uniform(3.6, 4.2), 2),
            "signal_strength_dbm": random.randint(-90, -60),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return data
    
    def generate_flow_data(self) -> dict:
        """
        Generate flow meter data (when pump is running)
        """
        # Simulate flow rate (7 L/min nominal)
        flow_rate = random.uniform(6.5, 7.5)
        
        data = {
            "node_id": "flow_1",
            "flow_rate_lpm": round(flow_rate, 2),
            "total_volume_liters": round(random.uniform(0, 200), 2),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return data
    
    def publish_data(self, topic: str, data: dict):
        """
        Publish data to MQTT topic
        """
        try:
            message = json.dumps(data)
            result = self.client.publish(topic, message, qos=1)
            
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f"📡 Published to {topic}: Moisture={data.get('moisture_percent', 'N/A')}%, Temp={data.get('temperature_celsius', 'N/A')}°C")
            else:
                logger.error(f"Failed to publish to {topic}")
                
        except Exception as e:
            logger.error(f"Error publishing data: {e}")
    
    def run(self, interval: int = 10):
        """
        Run the simulator
        
        Args:
            interval: Seconds between readings (default: 10)
        """
        logger.info(f"🌱 Starting sensor simulator (interval: {interval}s)")
        logger.info("Press Ctrl+C to stop")
        
        try:
            while True:
                # Generate and publish soil data
                soil_data = self.generate_soil_data()
                self.publish_data("farm/sensors/soil", soil_data)
                
                # Occasionally publish flow data
                if random.random() < 0.3:  # 30% of the time
                    flow_data = self.generate_flow_data()
                    self.publish_data("farm/sensors/flow", flow_data)
                
                # Wait for next reading
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logger.info("\n🛑 Simulator stopped by user")
        except Exception as e:
            logger.error(f"Simulator error: {e}")
        finally:
            self.disconnect()

def main():
    """
    Main entry point
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="WiEmpower Sensor Simulator")
    parser.add_argument("--host", default="localhost", help="MQTT broker host")
    parser.add_argument("--port", type=int, default=1883, help="MQTT broker port")
    parser.add_argument("--interval", type=int, default=10, help="Seconds between readings")
    
    args = parser.parse_args()
    
    # Create and run simulator
    simulator = SensorSimulator(broker_host=args.host, broker_port=args.port)
    simulator.connect()
    
    # Give MQTT client time to connect
    time.sleep(2)
    
    simulator.run(interval=args.interval)

if __name__ == "__main__":
    main()
