import paho.mqtt.client as mqtt
import json
import logging
from typing import Callable, Optional
from config import settings

logger = logging.getLogger(__name__)

class MQTTHandler:
    """
    MQTT client for communicating with sensors and actuators
    """
    
    def __init__(self):
        self.client: Optional[mqtt.Client] = None
        self.connected = False
        self.message_callbacks = {}
        
    async def connect(self):
        """
        Connect to MQTT broker
        """
        try:
            self.client = mqtt.Client(client_id="wiempower_backend")
            
            # Set callbacks
            self.client.on_connect = self._on_connect
            self.client.on_disconnect = self._on_disconnect
            self.client.on_message = self._on_message
            
            # Set credentials if provided
            if settings.MQTT_USERNAME and settings.MQTT_PASSWORD:
                self.client.username_pw_set(
                    settings.MQTT_USERNAME,
                    settings.MQTT_PASSWORD
                )
            
            # Connect
            self.client.connect(
                settings.MQTT_BROKER_HOST,
                settings.MQTT_BROKER_PORT,
                keepalive=60
            )
            
            # Start loop in background
            self.client.loop_start()
            
            logger.info(f"MQTT connecting to {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}")
            
        except Exception as e:
            logger.error(f"MQTT connection failed: {e}")
            self.connected = False
    
    async def disconnect(self):
        """
        Disconnect from MQTT broker
        """
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            self.connected = False
            logger.info("MQTT disconnected")
    
    def _on_connect(self, client, userdata, flags, rc):
        """
        Callback when connected to broker
        """
        if rc == 0:
            self.connected = True
            logger.info("MQTT connected successfully")
            
            # Subscribe to sensor topics
            self.client.subscribe("farm/sensors/#")
            self.client.subscribe("farm/actuators/#")
            self.client.subscribe("farm/alerts/#")
            
            logger.info("Subscribed to farm topics")
        else:
            self.connected = False
            logger.error(f"MQTT connection failed with code {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        """
        Callback when disconnected from broker
        """
        self.connected = False
        if rc != 0:
            logger.warning(f"MQTT unexpected disconnection (code {rc})")
        else:
            logger.info("MQTT disconnected cleanly")
    
    def _on_message(self, client, userdata, msg):
        """
        Callback when message received
        """
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode())
            
            logger.debug(f"MQTT received: {topic} -> {payload}")
            
            # Call registered callbacks
            if topic in self.message_callbacks:
                for callback in self.message_callbacks[topic]:
                    callback(topic, payload)
            
            # Call wildcard callbacks
            for pattern, callbacks in self.message_callbacks.items():
                if '#' in pattern or '+' in pattern:
                    if self._topic_matches(pattern, topic):
                        for callback in callbacks:
                            callback(topic, payload)
                            
        except Exception as e:
            logger.error(f"Error processing MQTT message: {e}")
    
    def _topic_matches(self, pattern: str, topic: str) -> bool:
        """
        Check if topic matches pattern with wildcards
        """
        pattern_parts = pattern.split('/')
        topic_parts = topic.split('/')
        
        if len(pattern_parts) > len(topic_parts):
            return False
        
        for i, part in enumerate(pattern_parts):
            if part == '#':
                return True
            if part == '+':
                continue
            if i >= len(topic_parts) or part != topic_parts[i]:
                return False
        
        return len(pattern_parts) == len(topic_parts)
    
    def subscribe(self, topic: str, callback: Callable):
        """
        Subscribe to topic with callback
        
        Args:
            topic: MQTT topic (can include wildcards)
            callback: Function to call when message received
        """
        if topic not in self.message_callbacks:
            self.message_callbacks[topic] = []
        
        self.message_callbacks[topic].append(callback)
        
        if self.client and self.connected:
            self.client.subscribe(topic)
            logger.info(f"Subscribed to {topic}")
    
    def publish(self, topic: str, payload: dict, qos: int = 1):
        """
        Publish message to topic
        
        Args:
            topic: MQTT topic
            payload: Message payload (will be JSON encoded)
            qos: Quality of Service (0, 1, or 2)
        """
        if not self.client or not self.connected:
            logger.warning("MQTT not connected, cannot publish")
            return False
        
        try:
            message = json.dumps(payload)
            result = self.client.publish(topic, message, qos=qos)
            
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.debug(f"Published to {topic}: {payload}")
                return True
            else:
                logger.error(f"Failed to publish to {topic}")
                return False
                
        except Exception as e:
            logger.error(f"Error publishing to MQTT: {e}")
            return False
    
    def is_connected(self) -> bool:
        """
        Check if connected to broker
        """
        return self.connected

# Global instance
mqtt_handler = MQTTHandler()
