# Beacon System - API Documentation

This document describes the REST API and WebSocket interface for the Beacon System.

## Base URL

- **Development**: `http://localhost:3000`
- **Production**: `https://your-beacon-server.com`

## Authentication

Currently, the API does not require authentication. For production deployments, consider implementing:
- API keys for device registration
- JWT tokens for administrative access
- OAuth2 for third-party integrations

## REST API Endpoints

### Health Check

Check server health and status.

**GET** `/api/health`

#### Response
```json
{
  "status": "healthy",
  "timestamp": 1694123456.789,
  "connected_devices": 5,
  "uptime_seconds": 3600.5
}
```

#### Status Codes
- `200` - Server healthy
- `500` - Server error

---

### Device Registration

Register a device via HTTP (alternative to WebSocket registration).

**POST** `/api/devices/register`

#### Request Body
```json
{
  "device_id": "ESP_ABC123",
  "version": "1.0"
}
```

#### Response
```json
{
  "status": "success",
  "message": "Device ESP_ABC123 registered via HTTP",
  "device_id": "ESP_ABC123"
}
```

#### Status Codes
- `200` - Registration successful
- `400` - Invalid request body
- `500` - Server error

---

### Device Heartbeat

Update device last-seen timestamp via HTTP.

**POST** `/api/devices/heartbeat`

#### Request Body
```json
{
  "device_id": "ESP_ABC123"
}
```

#### Response
```json
{
  "status": "success",
  "timestamp": 1694123456.789
}
```

#### Status Codes
- `200` - Heartbeat updated
- `400` - Invalid request body
- `404` - Device not found
- `500` - Server error

---

### List Devices

Get list of all connected devices.

**GET** `/api/devices`

#### Response
```json
{
  "devices": [
    {
      "device_id": "ESP_ABC123",
      "last_seen": "2023-09-07T15:30:56.789Z",
      "version": "1.0",
      "status": "connected"
    },
    {
      "device_id": "ESP_DEF456", 
      "last_seen": "2023-09-07T15:30:45.123Z",
      "version": "1.0",
      "status": "connected"
    }
  ],
  "total_devices": 2
}
```

#### Status Codes
- `200` - Success
- `500` - Server error

---

### Trigger Signal

Manually trigger a signal broadcast (useful for testing or external integrations).

**POST** `/api/signal`

#### Request Body
```json
{
  "device_id": "ESP_ABC123"
}
```

#### Response
```json
{
  "status": "success",
  "devices_notified": 4,
  "failed_notifications": 0,
  "timestamp": 1694123456.789
}
```

#### Status Codes
- `200` - Signal broadcast successful
- `400` - Invalid request body
- `404` - Device not found
- `500` - Server error

---

### Signal History

Get recent signal broadcast history.

**GET** `/api/signals?limit=100`

#### Query Parameters
- `limit` (optional): Number of recent signals to return (default: 100, max: 1000)

#### Response
```json
{
  "signals": [
    {
      "from_device": "ESP_ABC123",
      "timestamp": "2023-09-07T15:30:56.789Z",
      "message_id": "sig_1694123456789"
    },
    {
      "from_device": "ESP_DEF456",
      "timestamp": "2023-09-07T15:25:30.456Z", 
      "message_id": "sig_1694123130456"
    }
  ],
  "total_signals": 2
}
```

#### Status Codes
- `200` - Success
- `400` - Invalid query parameters
- `500` - Server error

---

## WebSocket API

The WebSocket endpoint provides real-time bidirectional communication between devices and the server.

### Connection

**WebSocket** `/ws`

### Message Format

All WebSocket messages are JSON objects with a `type` field indicating the message type.

### Device-to-Server Messages

#### Device Registration

Register a device with the server.

```json
{
  "type": "register",
  "deviceId": "ESP_ABC123",
  "version": "1.0",
  "timestamp": 1694123456789
}
```

**Response**: Server confirms registration
```json
{
  "type": "registration_confirmed",
  "device_id": "ESP_ABC123", 
  "timestamp": 1694123456.789
}
```

#### Heartbeat

Send periodic heartbeat to maintain connection.

```json
{
  "type": "heartbeat",
  "deviceId": "ESP_ABC123",
  "timestamp": 1694123456789
}
```

**Response**: No direct response (server updates internal state)

#### Signal Broadcast

Broadcast a signal to all other connected devices.

```json
{
  "type": "signal",
  "deviceId": "ESP_ABC123", 
  "timestamp": 1694123456789
}
```

**Response**: Signal broadcasted to all other devices

### Server-to-Device Messages

#### Signal Notification

Notify device of signal from another device.

```json
{
  "type": "signal",
  "fromDevice": "ESP_DEF456",
  "timestamp": 1694123456.789,
  "message_id": "sig_1694123456789"
}
```

#### Ping Request

Server ping to verify device connectivity.

```json
{
  "type": "ping",
  "timestamp": 1694123456.789
}
```

**Expected Response**: Device should send heartbeat message

#### Configuration Update

Send configuration updates to device (future feature).

```json
{
  "type": "config",
  "settings": {
    "heartbeat_interval": 30000,
    "signal_timeout": 5000
  }
}
```

#### Error Messages

Server error notifications.

```json
{
  "type": "error",
  "message": "Invalid JSON format",
  "code": "PARSE_ERROR"
}
```

Common error codes:
- `PARSE_ERROR` - Invalid JSON
- `MISSING_FIELD` - Required field missing
- `INVALID_TYPE` - Unknown message type
- `DEVICE_NOT_FOUND` - Device ID not registered

### Connection States

1. **Initial Connection**: Client connects to `/ws`
2. **Registration**: Client sends `register` message
3. **Active**: Client can send signals and heartbeats
4. **Disconnection**: Connection lost or closed

### Connection Management

#### Automatic Reconnection

Devices should implement automatic reconnection with exponential backoff:

```
Initial delay: 1 second
Max delay: 30 seconds  
Backoff factor: 2.0
Max retries: Unlimited
```

#### Heartbeat Requirements

- Devices must send heartbeat every 30 seconds
- Server removes devices after 5 minutes without heartbeat
- Ping messages reset the heartbeat timer

#### Error Handling

Clients should handle:
- Connection timeouts
- Invalid message formats
- Server errors
- Network interruptions

## Rate Limiting

To prevent abuse, the server implements rate limiting:

- **Signals**: 10 per second per device
- **Heartbeats**: 1 per second per device  
- **Registration**: 1 per minute per IP
- **HTTP API**: 100 requests per minute per IP

Clients exceeding limits will receive:
- WebSocket: Error message then connection closure
- HTTP: `429 Too Many Requests` status

## Error Responses

### HTTP Error Format

```json
{
  "error": {
    "code": "DEVICE_NOT_FOUND",
    "message": "Device with ID 'ESP_ABC123' not found",
    "timestamp": "2023-09-07T15:30:56.789Z"
  }
}
```

### WebSocket Error Format

```json
{
  "type": "error",
  "code": "INVALID_MESSAGE",
  "message": "Message type 'unknown' is not supported",
  "timestamp": 1694123456.789
}
```

### Common Error Codes

- `DEVICE_NOT_FOUND` - Device ID not registered
- `INVALID_MESSAGE` - Malformed message
- `RATE_LIMIT_EXCEEDED` - Too many requests
- `SERVER_ERROR` - Internal server error
- `TIMEOUT` - Request timeout

## SDKs and Examples

### Python Client Example

```python
import asyncio
import websockets
import json

async def beacon_client():
    uri = "ws://localhost:3000/ws"
    async with websockets.connect(uri) as websocket:
        # Register device
        await websocket.send(json.dumps({
            "type": "register",
            "deviceId": "PYTHON_CLIENT",
            "version": "1.0"
        }))
        
        # Send signal
        await websocket.send(json.dumps({
            "type": "signal", 
            "deviceId": "PYTHON_CLIENT"
        }))
        
        # Listen for messages
        async for message in websocket:
            data = json.loads(message)
            print(f"Received: {data}")

asyncio.run(beacon_client())
```

### JavaScript Client Example

```javascript
const ws = new WebSocket('ws://localhost:3000/ws');

ws.onopen = function() {
    // Register device
    ws.send(JSON.stringify({
        type: 'register',
        deviceId: 'JS_CLIENT', 
        version: '1.0'
    }));
};

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
    
    if (data.type === 'signal') {
        console.log(`Signal from ${data.fromDevice}`);
    }
};

// Send signal
function sendSignal() {
    ws.send(JSON.stringify({
        type: 'signal',
        deviceId: 'JS_CLIENT'
    }));
}
```

### cURL Examples

```bash
# Check server health
curl http://localhost:3000/api/health

# List devices
curl http://localhost:3000/api/devices

# Trigger signal
curl -X POST http://localhost:3000/api/signal \
  -H "Content-Type: application/json" \
  -d '{"device_id": "TEST_DEVICE"}'

# Get signal history
curl http://localhost:3000/api/signals?limit=50
```

## Dashboard Interface

The server provides a web-based dashboard at the root URL (`/`) with:

- Real-time device status
- Signal activity log
- Manual signal testing
- Server health monitoring

The dashboard uses the same WebSocket and REST APIs described above.

## Monitoring and Metrics

### Health Monitoring

Monitor these endpoints for system health:

- `/api/health` - Overall server status
- `/api/devices` - Connected device count
- `/api/signals` - Signal activity rate

### Performance Metrics

Key metrics to track:

- **Device count**: Number of connected devices
- **Signal rate**: Signals per minute  
- **Connection uptime**: Device connection duration
- **Error rate**: Failed messages per minute
- **Response time**: API response latency

### Logging

The server logs important events:

- Device connections/disconnections
- Signal broadcasts
- API requests
- Errors and warnings

Log format: `[timestamp] [level] [message]`

## Security Considerations

### Current Implementation

The current implementation is designed for trusted networks and development use. It does not include:
- Authentication
- Encryption (except TLS at transport layer)
- Authorization controls
- Input sanitization beyond basic validation

### Production Recommendations

For production deployment:

1. **Enable HTTPS/WSS**: Use TLS encryption
2. **Add authentication**: API keys or JWT tokens
3. **Input validation**: Sanitize all inputs
4. **Rate limiting**: Prevent abuse
5. **Monitoring**: Log security events
6. **Network security**: Firewall rules, VPN access

### Vulnerability Reporting

If you discover security vulnerabilities, please report them responsibly through the project's security contact channels.