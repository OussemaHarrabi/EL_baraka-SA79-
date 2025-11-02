from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
import json
import logging
import asyncio

router = APIRouter()
logger = logging.getLogger(__name__)

class ConnectionManager:
    """
    Manages WebSocket connections for real-time updates
    """
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)
    
    async def broadcast(self, message: dict):
        """
        Broadcast message to all connected clients
        """
        message_str = json.dumps(message)
        for connection in self.active_connections:
            try:
                await connection.send_text(message_str)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")

manager = ConnectionManager()

@router.websocket("/live")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time sensor data and system updates
    
    Clients can connect to receive:
    - Real-time sensor readings
    - Irrigation status updates
    - Alerts and notifications
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Keep connection alive and receive any client messages
            data = await websocket.receive_text()
            
            # Echo back for testing
            await manager.send_personal_message(
                json.dumps({"type": "ack", "message": "Message received"}),
                websocket
            )
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


async def broadcast_sensor_update(data: dict):
    """
    Broadcast sensor data update to all connected clients
    
    Args:
        data: Sensor data dictionary
    """
    message = {
        "type": "sensor_update",
        "data": data,
        "timestamp": data.get("timestamp")
    }
    await manager.broadcast(message)


async def broadcast_irrigation_update(event_id: int, status: str, data: dict = None):
    """
    Broadcast irrigation status update
    
    Args:
        event_id: Irrigation event ID
        status: Event status (started, stopped, completed, error)
        data: Additional event data
    """
    message = {
        "type": "irrigation_update",
        "event_id": event_id,
        "status": status,
        "data": data or {}
    }
    await manager.broadcast(message)


async def broadcast_alert(alert_type: str, message: str, severity: str = "info"):
    """
    Broadcast alert to all clients
    
    Args:
        alert_type: Type of alert (low_moisture, pump_error, etc.)
        message: Alert message
        severity: Severity level (info, warning, critical)
    """
    alert = {
        "type": "alert",
        "alert_type": alert_type,
        "message": message,
        "severity": severity
    }
    await manager.broadcast(alert)
