# Beacon System - Detailed Setup Guide

This guide provides step-by-step instructions for setting up the complete Beacon System.

## Prerequisites

### Software Requirements

#### For Server Deployment
- Docker 20.0+ and Docker Compose 2.0+
- Python 3.11+ (optional, for development)
- Git (for cloning repository)

#### For Device Programming
- PlatformIO Core 6.0+ (recommended)
  ```bash
  pip install platformio
  ```
- OR Arduino IDE 2.0+ with ESP8266 board package
- USB-to-Serial drivers for your ESP8266 board

#### For Testing
- Python 3.8+ with websockets library
  ```bash
  pip install websockets
  ```

### Hardware Requirements

#### Minimum ESP8266 Setup
- ESP8266 development board (NodeMCU v3, Wemos D1 Mini, etc.)
- USB cable (micro-USB or USB-C depending on board)
- Breadboard and jumper wires
- 1x Push button
- 1x LED (any color)  
- 1x 220Ω resistor
- 1x Buzzer (optional, 3-5V active buzzer)

#### Recommended ESP8266 Setup
- Multiple ESP8266 boards for testing network effects
- Enclosure/case for finished devices
- External antenna (for better WiFi range)
- Battery pack for portable operation

## Step 1: Server Setup

### Option A: Docker Deployment (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd beacon
   ```

2. **Deploy using script**
   ```bash
   ./scripts/deploy_server.sh
   ```

3. **Verify deployment**
   - Open http://localhost:3000 in browser
   - Check that dashboard loads correctly
   - Verify "Server Status" shows "healthy"

### Option B: Manual Docker Deployment

1. **Build and run server**
   ```bash
   cd server
   docker build -t beacon-server .
   docker run -d -p 3000:3000 --name beacon-server beacon-server
   ```

2. **Check logs**
   ```bash
   docker logs beacon-server
   ```

### Option C: Development Setup

1. **Install Python dependencies**
   ```bash
   cd server
   pip install -r requirements.txt
   ```

2. **Run server**
   ```bash
   python beacon_server.py
   ```

### Server Configuration

The server can be configured using environment variables:

```bash
# Production deployment example
docker run -d \
  -p 3000:3000 \
  -e LOG_LEVEL=INFO \
  -e MAX_DEVICES=500 \
  -e HEARTBEAT_TIMEOUT=300 \
  --name beacon-server \
  beacon-server
```

## Step 2: Hardware Assembly

### Basic Circuit Diagram

```
ESP8266 NodeMCU v3 Pin Mapping:
┌─────────────────────────┐
│  [D0] GPIO16            │
│  [D1] GPIO5             │
│  [D2] GPIO4             │
│  [D3] GPIO0  ←── Button │ (to GND)
│  [D4] GPIO2  ←── LED    │ (+ 220Ω resistor to GND)
│  [D5] GPIO14 ←── Buzzer │ (+ to pin, - to GND)  
│  [D6] GPIO12            │
│  [D7] GPIO13            │
│  [D8] GPIO15            │
│  [GND]       ←── Common │ (Button, LED, Buzzer)
│  [3V3]                  │
│  [VIN]       ←── 5V USB │
└─────────────────────────┘
```

### Assembly Steps

1. **Prepare the breadboard**
   - Place ESP8266 on breadboard
   - Connect power rails (3.3V and GND)

2. **Connect the button**
   ```
   Button: One side to GPIO0 (D3), other side to GND
   Note: GPIO0 has internal pullup, no external resistor needed
   ```

3. **Connect the LED**
   ```
   LED Anode (long leg) → 220Ω Resistor → GPIO2 (D4)
   LED Cathode (short leg) → GND
   ```

4. **Connect the buzzer (optional)**
   ```
   Buzzer Positive → GPIO14 (D5)
   Buzzer Negative → GND
   ```

5. **Double-check connections**
   - Ensure no short circuits
   - Verify power connections
   - Test continuity with multimeter

## Step 3: Firmware Configuration

### Configure Device Settings

1. **Run configuration script**
   ```bash
   ./scripts/flash_firmware.py --config
   ```

2. **Enter your network details**
   ```
   WiFi SSID: YourWiFiNetwork
   WiFi Password: YourWiFiPassword
   Server Host: localhost  (or your server IP/domain)
   Server Port: 3000
   ```

3. **Configuration is saved** to `scripts/device_config.json`

### Manual Configuration (Alternative)

Edit `firmware/beacon_device.ino` directly:

```cpp
const char* DEFAULT_WIFI_SSID = "YourWiFiNetwork";
const char* DEFAULT_WIFI_PASS = "YourWiFiPassword";
const char* DEFAULT_SERVER_HOST = "your-server.com";
const int DEFAULT_SERVER_PORT = 3000;
```

## Step 4: Firmware Flashing

### Automatic Flashing (Recommended)

1. **Connect ESP8266 via USB**
   - Plug device into computer
   - Install drivers if needed (CH340, CP2102, FTDI, etc.)

2. **Flash firmware**
   ```bash
   ./scripts/flash_firmware.py
   ```

3. **Monitor serial output**
   ```bash
   pio device monitor --port /dev/ttyUSB0 --baud 115200
   ```

### Manual Flashing with PlatformIO

1. **Navigate to firmware directory**
   ```bash
   cd firmware
   ```

2. **Build and upload**
   ```bash
   pio run --target upload --upload-port /dev/ttyUSB0
   ```

3. **Monitor device**
   ```bash
   pio device monitor --port /dev/ttyUSB0
   ```

### Manual Flashing with Arduino IDE

1. **Install ESP8266 board package**
   - File → Preferences → Additional Board Manager URLs
   - Add: `http://arduino.esp8266.com/stable/package_esp8266com_index.json`
   - Tools → Board → Board Manager → Search "ESP8266" → Install

2. **Install required libraries**
   - ArduinoJson (by Benoit Blanchon)
   - WebSockets (by Markus Sattler)

3. **Configure Arduino IDE**
   - Tools → Board → ESP8266 Boards → NodeMCU 1.0
   - Tools → Upload Speed → 921600
   - Tools → Port → (select your device)

4. **Upload sketch**
   - Open `firmware/beacon_device.ino`
   - Click Upload button

## Step 5: Testing and Verification

### Test 1: Device Connection

1. **Check serial monitor output**
   ```
   Beacon Device Starting...
   Connecting to WiFi: YourNetwork
   WiFi connected! IP: 192.168.1.100
   Connecting to WebSocket: localhost:3000
   WebSocket Connected to: ws://localhost:3000/ws
   Device registered: ESP_ABC123
   ```

2. **Verify LED status**
   - Fast blink: Disconnected (troubleshoot network)
   - Medium blink: Connecting (wait a moment)
   - Solid on: Connected successfully ✅

### Test 2: Server Dashboard

1. **Open dashboard** at http://localhost:3000

2. **Verify device appears** in connected devices list

3. **Check device details**
   - Device ID (ESP_XXXXXX)
   - Connection status
   - Last seen timestamp

### Test 3: Signal Broadcasting

1. **Press button** on any device
   - LED should flash 3 times
   - Buzzer should beep 3 times (if connected)

2. **Check other devices** receive signal
   - All other connected devices should flash/beep
   - Dashboard should show signal in activity log

### Test 4: Automated Testing

1. **Run test suite**
   ```bash
   ./scripts/test_beacon.py --mode auto
   ```

2. **Expected output**
   ```
   ✅ Test 1: Heartbeat - PASS
   ✅ Test 2: Signal broadcast - PASS
   ✅ Test 3: Rapid signals (5 signals) - PASS
   🎉 Automated tests completed!
   ```

## Step 6: Multi-Device Setup

### Flash Multiple Devices

1. **Flash first device**
   ```bash
   ./scripts/flash_firmware.py --batch
   ```

2. **Connect second device**
   - Unplug first device
   - Connect second device
   - Flash with same configuration

3. **Repeat for additional devices**

### Test Network Effect

1. **Power on all devices**
   - Each should connect and register
   - Dashboard should show all devices

2. **Test signal propagation**
   - Press button on any device
   - All other devices should respond
   - Check dashboard for signal logs

### Network Troubleshooting

**Device won't connect to WiFi:**
- Check SSID and password spelling
- Ensure 2.4GHz network (ESP8266 doesn't support 5GHz)
- Move closer to router
- Check if network has client isolation enabled

**Device connects to WiFi but not server:**
- Verify server is running (`docker ps`)
- Check server logs (`docker logs beacon-server`)
- Test server connectivity (`curl http://localhost:3000/api/health`)
- Check firewall settings

**Signals not broadcasting:**
- Confirm WebSocket connection in serial monitor
- Check server dashboard for active devices
- Verify button wiring and debouncing
- Monitor server logs for errors

## Advanced Configuration

### Custom Pin Mapping

Edit `firmware/beacon_device.ino`:

```cpp
#define BUTTON_PIN 0    // Change to your button pin
#define LED_PIN 2       // Change to your LED pin  
#define BUZZER_PIN 14   // Change to your buzzer pin
```

### Network Settings

```cpp
// Static IP configuration (optional)
IPAddress local_IP(192, 168, 1, 100);
IPAddress gateway(192, 168, 1, 1);  
IPAddress subnet(255, 255, 255, 0);
IPAddress primaryDNS(8, 8, 8, 8);

// Apply in setup()
WiFi.config(local_IP, gateway, subnet, primaryDNS);
```

### Server Customization

Edit `server/beacon_server.py`:

```python
# Adjust timeouts
self.device_timeout = timedelta(minutes=10)  # Device timeout
HEARTBEAT_INTERVAL = 60000  # Heartbeat frequency (ms)

# Adjust limits  
self.max_history = 5000  # Signal history limit
MAX_DEVICES = 1000       # Maximum connected devices
```

## Production Deployment

### Cloud Deployment

1. **Deploy server to cloud**
   - AWS: ECS, EKS, or EC2
   - Google Cloud: Cloud Run or GKE  
   - Azure: Container Instances or AKS
   - DigitalOcean: App Platform or Droplets

2. **Update device configuration**
   ```bash
   ./scripts/flash_firmware.py --config
   # Enter your cloud server domain/IP
   ```

3. **Test connectivity**
   ```bash
   ./scripts/test_beacon.py --host your-server.com --port 3000
   ```

### SSL/HTTPS Setup

For production, enable SSL:

1. **Obtain SSL certificate** (Let's Encrypt, CloudFlare, etc.)

2. **Configure reverse proxy** (nginx, Apache, CloudFlare)

3. **Update firmware** to use WSS (WebSocket Secure)
   ```cpp
   const char* DEFAULT_SERVER_HOST = "your-server.com";
   const int DEFAULT_SERVER_PORT = 443;  // HTTPS port
   ```

### Monitoring and Maintenance

1. **Server monitoring**
   - Health endpoint: `/api/health`
   - Metrics: Connected devices, signal rate
   - Logs: Connection events, errors

2. **Device monitoring**  
   - Serial output for debugging
   - LED status indicators
   - Heartbeat frequency

3. **Maintenance tasks**
   - Regular device firmware updates
   - Server security patches
   - Database cleanup (if implemented)

## Next Steps

- **Scale testing**: Try with 10+ devices
- **Range testing**: Test WiFi coverage limits
- **Performance testing**: Use stress test mode
- **Custom features**: Modify firmware for specific use cases
- **Integration**: Connect to other systems via API

For troubleshooting help, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)