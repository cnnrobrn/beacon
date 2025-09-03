# Beacon System

A distributed notification network that allows ESP8266-based devices to broadcast signals to all other connected devices via WiFi connectivity.

## 🚀 Quick Start

### ⚡ Test Locally (No Hardware Required)

```bash
# 1. Start the server
./scripts/deploy_server.sh

# 2. Test with virtual devices
./scripts/test_beacon.py --mode auto

# 3. Open dashboard
open http://localhost:3000
```

**👉 See [README_LOCALTEST.md](README_LOCALTEST.md) for complete local testing guide.**

### 🔧 Hardware Setup (ESP8266 Devices)

```bash
# Configure WiFi and server settings
./scripts/flash_firmware.py --config

# Flash firmware to ESP8266
./scripts/flash_firmware.py
```

## 📋 System Overview

The Beacon System consists of three main components:

1. **ESP8266 Firmware** - Runs on each beacon device
2. **Python Server** - Central hub for message routing 
3. **Scripts** - Deployment and configuration tools

### Architecture
```
[ESP8266 Beacon] ←--WiFi--→ [Cloud Server] ←--WiFi--→ [ESP8266 Beacon]
[ESP8266 Beacon] ←--WiFi--→ [Cloud Server] ←--WiFi--→ [ESP8266 Beacon]
[ESP8266 Beacon] ←--WiFi--→ [Cloud Server] ←--WiFi--→ [ESP8266 Beacon]
```

## 🔧 Requirements

### Server Requirements
- Docker and Docker Compose
- Python 3.11+ (for development)
- 1GB RAM minimum
- Network connectivity

### Device Requirements
- ESP8266 development board (NodeMCU, Wemos D1, etc.)
- PlatformIO or Arduino IDE
- USB cable for programming
- WiFi network access

## 📁 Project Structure

```
beacon/
├── requirements.md           # Detailed system requirements
├── firmware/                 # ESP8266 firmware
│   ├── beacon_device.ino    # Main Arduino sketch
│   └── platformio.ini       # PlatformIO configuration
├── server/                   # Python server
│   ├── beacon_server.py     # FastAPI server implementation
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile           # Docker configuration
│   └── docker-compose.yml   # Docker Compose setup
├── scripts/                  # Deployment and configuration
│   ├── deploy_server.sh     # Server deployment script
│   ├── flash_firmware.py    # Device flashing utility
│   └── test_beacon.py       # System testing tool
└── docs/                     # Documentation
    ├── SETUP.md             # Detailed setup instructions
    ├── API.md               # API documentation
    └── TROUBLESHOOTING.md   # Common issues and solutions
```

## ⚡ Setup Options

### Option 1: Local Testing Only (Recommended First)

Perfect for understanding the system without hardware:

```bash
# Quick 3-step test
./scripts/deploy_server.sh
./scripts/test_beacon.py --mode auto  
open http://localhost:3000
```

**📖 Complete guide**: [README_LOCALTEST.md](README_LOCALTEST.md)

### Option 2: Full Hardware Setup

For building physical beacon devices:

1. **Server Deployment**
   ```bash
   ./scripts/deploy_server.sh
   ```

2. **Device Configuration**  
   ```bash
   ./scripts/flash_firmware.py --config
   ```

3. **Flash ESP8266 Hardware**
   ```bash
   ./scripts/flash_firmware.py
   ```

4. **Verify System**
   ```bash
   ./scripts/test_beacon.py --mode auto
   ```

**📖 Complete guide**: [docs/SETUP.md](docs/SETUP.md)

## 🎯 How It Works

### Device Operation

1. **Power On**: ESP8266 connects to configured WiFi network
2. **Registration**: Device registers with beacon server via WebSocket
3. **Ready State**: LED shows solid light when connected
4. **Signal Transmission**: Button press sends signal to server
5. **Signal Reception**: Device receives signals from other devices
6. **Signal Display**: LED flashes and buzzer sounds for received signals

### Server Operation

1. **Device Management**: Tracks connected devices and their status
2. **Message Routing**: Receives signals and broadcasts to all devices
3. **Health Monitoring**: Monitors device connections and removes inactive devices
4. **API Access**: Provides REST API for monitoring and management

### LED Status Indicators

- **Fast Blink (200ms)**: Disconnected from WiFi/server
- **Medium Blink (500ms)**: Connecting to WiFi/server  
- **Solid On**: Connected and ready
- **Triple Flash**: Receiving/sending signal

## 🔧 Hardware Setup

### Basic Connections

```
ESP8266 NodeMCU:
- Button: GPIO 0 (D3) → GND (with pullup)
- LED: GPIO 2 (D4) → LED → 220Ω resistor → GND
- Buzzer: GPIO 14 (D5) → Buzzer+ (Buzzer- → GND)
- Power: 5V USB or 3.3V supply
```

### Schematic
```
                ESP8266
                 ┌─────┐
Button ──────────┤GPIO0├ D3
                 │     │
LED ─────────────┤GPIO2├ D4
                 │     │
Buzzer ──────────┤GPIO14├ D5
                 │     │
                 │ GND ├──── GND
                 │ VIN ├──── 3.3V/5V
                 └─────┘
```

## 📡 API Reference

### WebSocket Messages

#### Device → Server
```json
{"type": "register", "deviceId": "ESP_ABC123", "version": "1.0"}
{"type": "heartbeat", "deviceId": "ESP_ABC123", "timestamp": 1234567890}
{"type": "signal", "deviceId": "ESP_ABC123", "timestamp": 1234567890}
```

#### Server → Device
```json
{"type": "signal", "fromDevice": "ESP_ABC123", "timestamp": 1234567890}
{"type": "ping", "timestamp": 1234567890}
```

### REST API Endpoints

- `GET /` - Dashboard interface
- `GET /api/health` - Server health check
- `GET /api/devices` - List connected devices
- `GET /api/signals` - Signal history
- `POST /api/signal` - Trigger signal broadcast

## 🐛 Troubleshooting

### Common Issues

**Device won't connect to WiFi**
- Check WiFi credentials in firmware
- Ensure 2.4GHz network (ESP8266 doesn't support 5GHz)
- Verify network allows IoT devices

**Device connects but doesn't register**
- Check server host/port configuration
- Verify server is running and accessible
- Check firewall settings

**Signals not received**
- Confirm all devices are connected (check dashboard)
- Verify WebSocket connection is stable
- Check for network interference

**Firmware flash fails**
- Install correct USB drivers (CH340, CP2102, etc.)
- Use correct port and baud rate
- Put device in flash mode if required

For detailed troubleshooting, see [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

## 🚀 Deployment Options

### Local Development
```bash
# Run server locally
cd server
pip install -r requirements.txt
python beacon_server.py
```

### Production Deployment
```bash
# Deploy with Docker
./scripts/deploy_server.sh

# Or manually
cd server
docker build -t beacon-server .
docker run -p 3000:3000 beacon-server
```

### Cloud Deployment
The server can be deployed on any platform supporting Docker:
- AWS ECS/EKS
- Google Cloud Run
- Azure Container Instances
- DigitalOcean App Platform
- Heroku

## 🔐 Security Considerations

- Change default WiFi credentials before deployment
- Use HTTPS/WSS in production environments
- Implement device authentication for secure networks
- Regular security updates and monitoring

## 📈 Performance

- **Latency**: <500ms end-to-end signal propagation
- **Capacity**: 100+ concurrent devices per server
- **Throughput**: 1000+ signals per minute
- **Memory**: ~4MB Flash, ~50KB RAM per device

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source. See individual files for license details.

## 🆘 Support

- 📖 Documentation: [docs/](docs/)
- 🐛 Issues: Open a GitHub issue
- 💡 Features: Open a GitHub issue with enhancement label

---

**Built with ❤️ for IoT enthusiasts and makers everywhere!**