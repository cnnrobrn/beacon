# Beacon System - Local Testing Guide

Quick guide to test the Beacon System on your local machine without any hardware.

## 🚀 One-Minute Setup

```bash
# 1. Start the server
./scripts/deploy_server.sh

# 2. Test the system (in a new terminal)
./scripts/test_beacon.py --mode auto

# 3. Open dashboard
open http://localhost:3000
```

That's it! The system is now running and tested locally.

## 📋 What Just Happened?

### Server Started
- ✅ Docker container running on port 3000
- ✅ WebSocket endpoint at `ws://localhost:3000/ws` 
- ✅ REST API at `http://localhost:3000/api`
- ✅ Web dashboard at `http://localhost:3000`

### Test Client Connected
- ✅ Virtual ESP8266 device registered
- ✅ Heartbeat messages sent automatically
- ✅ Signal broadcasting tested
- ✅ All communication protocols verified

## 🎮 Interactive Testing

### Multiple Virtual Devices

Simulate a real beacon network with multiple devices:

```bash
# Terminal 1: Start server
./scripts/deploy_server.sh

# Terminal 2: Device 1
./scripts/test_beacon.py

# Terminal 3: Device 2  
./scripts/test_beacon.py

# Terminal 4: Device 3
./scripts/test_beacon.py
```

In each device terminal:
- Type `s` + Enter to send signal
- Type `h` + Enter to send heartbeat
- Type `q` + Enter to quit

**Expected behavior**: When you press `s` in any terminal, all other terminals should show "📡 Signal received"

### Dashboard Testing

1. **Open Dashboard**: http://localhost:3000

2. **See Connected Devices**: Each test client appears as `TEST_XXXXXX`

3. **Manual Signal**: Click "Send Test Signal" button

4. **Watch Activity**: Real-time log shows all signals and connections

### API Testing

Test the REST API directly:

```bash
# Server health
curl http://localhost:3000/api/health

# List devices (should show your test clients)
curl http://localhost:3000/api/devices

# Send signal via API
curl -X POST http://localhost:3000/api/signal \
  -H "Content-Type: application/json" \
  -d '{"device_id": "API_TEST"}'

# View signal history
curl http://localhost:3000/api/signals?limit=10
```

## 🧪 Automated Test Suites

### Basic Test Suite
```bash
./scripts/test_beacon.py --mode auto
```

**Tests performed**:
- ✅ Device registration
- ✅ Heartbeat communication  
- ✅ Signal broadcasting
- ✅ Multiple rapid signals
- ✅ Connection stability

### Stress Testing
```bash
# 30-second stress test (10 signals/second)
./scripts/test_beacon.py --mode stress --duration 30

# 5-minute stress test
./scripts/test_beacon.py --mode stress --duration 300
```

**Measures**:
- Signal transmission rate
- Connection stability
- Server performance under load

### Network Testing
```bash
# Test with remote server
./scripts/test_beacon.py --host 192.168.1.100 --port 3000

# Test different modes
./scripts/test_beacon.py --mode interactive --host localhost
```

## 📊 What to Expect

### Normal Operation
```
🔌 Connecting to ws://localhost:3000/ws...
✅ Connected as device: TEST_1694123456
✅ Registration confirmed: TEST_1694123456
💓 Heartbeat sent
📡 Signal sent from TEST_1694123456
📡 Signal received from TEST_7891234567 at Mon Sep  7 15:30:56 2023
```

### Dashboard Activity
- **Connected Devices**: Shows all active test clients
- **Server Status**: "healthy" with device count
- **Activity Log**: Real-time signal and connection events
- **Test Signal Button**: Broadcasts to all connected devices

### Performance Metrics
- **Signal Latency**: Should be <100ms locally
- **Connection Time**: <1 second to connect and register
- **Throughput**: 100+ signals/second possible locally

## 🔧 Troubleshooting Local Tests

### Server Won't Start
```bash
# Check if port 3000 is in use
netstat -tulpn | grep 3000

# Check Docker status
docker ps

# View server logs
docker logs beacon-server
```

### Test Client Won't Connect
```bash
# Test server connectivity
curl http://localhost:3000/api/health

# Check server is accepting WebSocket connections
python -c "
import websockets, asyncio
async def test(): 
    async with websockets.connect('ws://localhost:3000/ws') as ws:
        print('WebSocket connection successful')
asyncio.run(test())
"
```

### No Signals Received
```bash
# Check dashboard for connected devices
open http://localhost:3000

# Verify devices are registered
curl http://localhost:3000/api/devices

# Check server logs for errors
docker logs beacon-server -f
```

## 🎯 Success Criteria

Your local test is working correctly when:

- ✅ Server starts without errors
- ✅ Dashboard shows connected test devices
- ✅ Sending signal in one terminal shows in others
- ✅ Dashboard activity log shows signals
- ✅ API endpoints return expected data
- ✅ Automated tests pass all checks

## 🔄 Reset Everything

If you need to start fresh:

```bash
# Stop all test clients (Ctrl+C)

# Stop and remove server
docker-compose down
docker system prune -f

# Restart server
./scripts/deploy_server.sh

# Test again
./scripts/test_beacon.py --mode auto
```

## 🚀 Next Steps After Local Testing

Once local testing is successful:

1. **Hardware Testing**: Flash real ESP8266 devices
2. **Network Testing**: Deploy server on different machine
3. **Production Deployment**: Use cloud hosting
4. **Scale Testing**: Test with more devices/higher load

## 💡 Tips for Best Results

- **Multiple Terminals**: Use multiple terminals to simulate device network effects
- **Browser DevTools**: Open browser console to see WebSocket traffic
- **Server Logs**: Keep `docker logs beacon-server -f` running in background
- **Network Monitor**: Use `netstat` or `ss` to monitor connections
- **Process Monitor**: Use `htop` or Activity Monitor to watch resource usage

---

**Ready to test with real hardware?** See the main [README.md](README.md) for ESP8266 setup instructions!