"""
Quick start script for WiEmpower Backend

This script helps you start the backend with proper configuration.
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import paho.mqtt.client
        print("✅ All dependencies installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e.name}")
        print("\nPlease install dependencies:")
        print("  pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists"""
    if not Path(".env").exists():
        print("⚠️  .env file not found")
        print("\nCreating .env from .env.example...")
        
        if Path(".env.example").exists():
            import shutil
            shutil.copy(".env.example", ".env")
            print("✅ .env file created")
            print("\n⚠️  Please edit .env file with your configuration")
            return True
        else:
            print("❌ .env.example not found")
            return False
    else:
        print("✅ .env file found")
        return True

def check_mqtt_broker():
    """Check if MQTT broker is accessible"""
    try:
        import paho.mqtt.client as mqtt
        
        client = mqtt.Client()
        result = client.connect("localhost", 1883, keepalive=5)
        client.disconnect()
        
        if result == 0:
            print("✅ MQTT broker is running")
            return True
        else:
            print("⚠️  MQTT broker not accessible")
            print("\nTo start Mosquitto:")
            print("  Windows: Start Mosquitto service")
            print("  Linux: sudo systemctl start mosquitto")
            print("  Mac: brew services start mosquitto")
            print("\nOr run without MQTT (limited functionality)")
            return False
    except Exception as e:
        print("⚠️  MQTT broker not accessible")
        print(f"   Error: {e}")
        return False

def start_backend():
    """Start the FastAPI backend"""
    print("\n" + "="*60)
    print("🚀 Starting WiEmpower Backend")
    print("="*60 + "\n")
    
    print("📡 API Server: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("🔌 WebSocket: ws://localhost:8000/ws/live")
    print("\nPress Ctrl+C to stop\n")
    
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n\n🛑 Backend stopped")

def main():
    """Main entry point"""
    print("="*60)
    print("WiEmpower Backend - Setup & Start")
    print("="*60 + "\n")
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check .env file
    check_env_file()
    
    # Check MQTT broker
    mqtt_available = check_mqtt_broker()
    
    if not mqtt_available:
        print("\n⚠️  Continuing without MQTT broker")
        print("   Sensor simulation will not work")
        response = input("\nContinue anyway? (y/n): ")
        if response.lower() != 'y':
            print("\nSetup cancelled")
            sys.exit(0)
    
    # Start backend
    start_backend()

if __name__ == "__main__":
    main()
