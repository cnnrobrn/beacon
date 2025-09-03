#!/usr/bin/env python3

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Set, Optional, List
from dataclasses import dataclass, asdict
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class Device:
    device_id: str
    websocket: WebSocket
    last_seen: datetime
    version: str = "1.0"
    
    def to_dict(self):
        return {
            "device_id": self.device_id,
            "last_seen": self.last_seen.isoformat(),
            "version": self.version,
            "status": "connected"
        }

@dataclass 
class SignalEvent:
    from_device: str
    timestamp: datetime
    message_id: str
    
    def to_dict(self):
        return {
            "from_device": self.from_device,
            "timestamp": self.timestamp.isoformat(),
            "message_id": self.message_id
        }

class BeaconServer:
    def __init__(self):
        self.devices: Dict[str, Device] = {}
        self.signal_history: List[SignalEvent] = []
        self.max_history = 1000
        self.device_timeout = timedelta(minutes=5)
        
    async def register_device(self, device_id: str, websocket: WebSocket, version: str = "1.0"):
        device = Device(
            device_id=device_id,
            websocket=websocket,
            last_seen=datetime.now(),
            version=version
        )
        
        self.devices[device_id] = device
        logger.info(f"Device registered: {device_id}")
        
        await self.send_to_device(device_id, {
            "type": "registration_confirmed",
            "device_id": device_id,
            "timestamp": time.time()
        })
        
    async def unregister_device(self, device_id: str):
        if device_id in self.devices:
            del self.devices[device_id]
            logger.info(f"Device unregistered: {device_id}")
    
    async def update_heartbeat(self, device_id: str):
        if device_id in self.devices:
            self.devices[device_id].last_seen = datetime.now()
            logger.debug(f"Heartbeat updated for device: {device_id}")
    
    async def send_to_device(self, device_id: str, message: dict):
        if device_id in self.devices:
            try:
                await self.devices[device_id].websocket.send_text(json.dumps(message))
                return True
            except Exception as e:
                logger.error(f"Failed to send message to {device_id}: {e}")
                await self.unregister_device(device_id)
                return False
        return False
    
    async def broadcast_signal(self, from_device_id: str):
        signal_event = SignalEvent(
            from_device=from_device_id,
            timestamp=datetime.now(),
            message_id=f"sig_{int(time.time() * 1000)}"
        )
        
        self.signal_history.append(signal_event)
        if len(self.signal_history) > self.max_history:
            self.signal_history.pop(0)
        
        message = {
            "type": "signal",
            "fromDevice": from_device_id,
            "timestamp": time.time(),
            "message_id": signal_event.message_id
        }
        
        successful_sends = 0
        failed_sends = 0
        
        for device_id, device in list(self.devices.items()):
            if device_id != from_device_id:
                success = await self.send_to_device(device_id, message)
                if success:
                    successful_sends += 1
                else:
                    failed_sends += 1
        
        logger.info(f"Signal broadcast from {from_device_id}: {successful_sends} delivered, {failed_sends} failed")
        return successful_sends, failed_sends
    
    async def cleanup_inactive_devices(self):
        current_time = datetime.now()
        inactive_devices = []
        
        for device_id, device in self.devices.items():
            if current_time - device.last_seen > self.device_timeout:
                inactive_devices.append(device_id)
        
        for device_id in inactive_devices:
            logger.info(f"Removing inactive device: {device_id}")
            await self.unregister_device(device_id)
    
    def get_device_list(self) -> List[dict]:
        return [device.to_dict() for device in self.devices.values()]
    
    def get_signal_history(self, limit: int = 100) -> List[dict]:
        return [event.to_dict() for event in self.signal_history[-limit:]]

beacon_server = BeaconServer()
app = FastAPI(title="Beacon Server", version="1.0.0")

class DeviceRegistration(BaseModel):
    device_id: str
    version: str = "1.0"

class HeartbeatRequest(BaseModel):
    device_id: str

class SignalRequest(BaseModel):
    device_id: str

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    device_id = None
    
    try:
        while True:
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                msg_type = message.get("type")
                
                if msg_type == "register":
                    device_id = message.get("deviceId")
                    version = message.get("version", "1.0")
                    
                    if not device_id:
                        await websocket.send_text(json.dumps({
                            "type": "error",
                            "message": "Device ID required"
                        }))
                        continue
                    
                    await beacon_server.register_device(device_id, websocket, version)
                
                elif msg_type == "heartbeat":
                    sender_id = message.get("deviceId")
                    if sender_id:
                        await beacon_server.update_heartbeat(sender_id)
                
                elif msg_type == "signal":
                    sender_id = message.get("deviceId")
                    if sender_id:
                        await beacon_server.update_heartbeat(sender_id)
                        await beacon_server.broadcast_signal(sender_id)
                
                else:
                    logger.warning(f"Unknown message type: {msg_type}")
                    
            except json.JSONDecodeError:
                logger.error(f"Invalid JSON received: {data}")
                await websocket.send_text(json.dumps({
                    "type": "error", 
                    "message": "Invalid JSON format"
                }))
    
    except WebSocketDisconnect:
        if device_id:
            await beacon_server.unregister_device(device_id)
            logger.info(f"WebSocket disconnected: {device_id}")
    
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if device_id:
            await beacon_server.unregister_device(device_id)

@app.post("/api/devices/register")
async def register_device_http(registration: DeviceRegistration):
    return {
        "status": "success",
        "message": f"Device {registration.device_id} registered via HTTP",
        "device_id": registration.device_id
    }

@app.post("/api/devices/heartbeat")
async def device_heartbeat(heartbeat: HeartbeatRequest):
    await beacon_server.update_heartbeat(heartbeat.device_id)
    return {"status": "success", "timestamp": time.time()}

@app.post("/api/signal")
async def trigger_signal(signal_req: SignalRequest):
    # Allow dashboard test signals even if device isn't registered
    if signal_req.device_id == "DASHBOARD_TEST":
        successful, failed = await beacon_server.broadcast_signal(signal_req.device_id)
        return {
            "status": "success",
            "devices_notified": successful,
            "failed_notifications": failed,
            "timestamp": time.time(),
            "source": "dashboard_test"
        }
    
    if signal_req.device_id not in beacon_server.devices:
        raise HTTPException(status_code=404, detail="Device not found")
    
    successful, failed = await beacon_server.broadcast_signal(signal_req.device_id)
    return {
        "status": "success",
        "devices_notified": successful,
        "failed_notifications": failed,
        "timestamp": time.time()
    }

@app.get("/api/devices")
async def list_devices():
    await beacon_server.cleanup_inactive_devices()
    return {
        "devices": beacon_server.get_device_list(),
        "total_devices": len(beacon_server.devices)
    }

@app.get("/api/signals")
async def get_signal_history(limit: int = 100):
    return {
        "signals": beacon_server.get_signal_history(limit),
        "total_signals": len(beacon_server.signal_history)
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "connected_devices": len(beacon_server.devices),
        "uptime_seconds": time.time()
    }

@app.get("/")
async def get_dashboard():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Beacon Server Dashboard</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .status { padding: 20px; background: #f0f0f0; border-radius: 5px; }
            .device { padding: 10px; margin: 10px 0; background: #e0e0e0; border-radius: 3px; }
            button { padding: 10px 20px; margin: 10px 0; background: #007cba; color: white; border: none; border-radius: 3px; cursor: pointer; }
            button:hover { background: #005a87; }
            #log { height: 300px; overflow-y: scroll; background: #000; color: #0f0; padding: 10px; font-family: monospace; }
        </style>
    </head>
    <body>
        <h1>Beacon Server Dashboard</h1>
        
        <div class="status">
            <h2>Server Status</h2>
            <p>Status: <span id="server-status">Loading...</span></p>
            <p>Connected Devices: <span id="device-count">0</span></p>
            <p>Last Updated: <span id="last-updated">Never</span></p>
        </div>
        
        <div>
            <h2>Connected Devices</h2>
            <div id="device-list">Loading devices...</div>
        </div>
        
        <div>
            <h2>Test Signal</h2>
            <button onclick="testSignal()">Send Test Signal</button>
        </div>
        
        <div>
            <h2>Activity Log</h2>
            <div id="log"></div>
        </div>
        
        <script>
            let ws = null;
            
            function log(message) {
                const logDiv = document.getElementById('log');
                const timestamp = new Date().toLocaleTimeString();
                logDiv.innerHTML += `[${timestamp}] ${message}\\n`;
                logDiv.scrollTop = logDiv.scrollHeight;
            }
            
            function updateStatus() {
                fetch('/api/devices')
                    .then(response => response.json())
                    .then(data => {
                        document.getElementById('device-count').textContent = data.total_devices;
                        document.getElementById('last-updated').textContent = new Date().toLocaleTimeString();
                        
                        const deviceList = document.getElementById('device-list');
                        if (data.devices.length === 0) {
                            deviceList.innerHTML = '<p>No devices connected</p>';
                        } else {
                            deviceList.innerHTML = data.devices.map(device => 
                                `<div class="device">
                                    <strong>${device.device_id}</strong> - ${device.status}
                                    <br>Last seen: ${new Date(device.last_seen).toLocaleString()}
                                    <br>Version: ${device.version}
                                </div>`
                            ).join('');
                        }
                    })
                    .catch(error => {
                        log('Error fetching devices: ' + error);
                    });
                    
                fetch('/api/health')
                    .then(response => response.json())
                    .then(data => {
                        document.getElementById('server-status').textContent = data.status;
                    })
                    .catch(error => {
                        document.getElementById('server-status').textContent = 'Error';
                        log('Health check failed: ' + error);
                    });
            }
            
            function testSignal() {
                fetch('/api/signal', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ device_id: 'DASHBOARD_TEST' })
                })
                .then(response => response.json())
                .then(data => {
                    log(`Test signal sent - ${data.devices_notified} devices notified`);
                })
                .catch(error => {
                    log('Test signal failed: ' + error);
                });
            }
            
            // Update every 5 seconds
            updateStatus();
            setInterval(updateStatus, 5000);
            
            log('Dashboard loaded');
        </script>
    </body>
    </html>
    """)

async def cleanup_task():
    while True:
        await asyncio.sleep(60)  # Run cleanup every minute
        await beacon_server.cleanup_inactive_devices()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(cleanup_task())
    logger.info("Beacon server started")

if __name__ == "__main__":
    uvicorn.run(
        "beacon_server:app",
        host="0.0.0.0",
        port=3000,
        log_level="info",
        reload=False
    )