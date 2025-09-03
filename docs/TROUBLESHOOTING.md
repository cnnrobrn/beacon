# Beacon System - Troubleshooting Guide

This guide helps resolve common issues with the Beacon System.

## Quick Diagnosis

### System Status Check

1. **Server Status**
   ```bash
   curl http://localhost:3000/api/health
   ```
   Expected: `{"status": "healthy", ...}`

2. **Docker Status**  
   ```bash
   docker ps | grep beacon
   ```
   Expected: Container running with status "Up"

3. **Device Status**
   - LED solid: Device connected ✅
   - LED blinking: Device connecting or disconnected ❌

## Server Issues

### Server Won't Start

**Symptoms**: Docker container exits immediately or fails to start

**Diagnosis**:
```bash
# Check container logs
docker logs beacon-server

# Check if port is in use
netstat -tulpn | grep 3000
```

**Solutions**:
1. **Port conflict**: Change port in docker-compose.yml
   ```yaml
   ports:
     - "3001:3000"  # Use different external port
   ```

2. **Docker daemon not running**: 
   ```bash
   sudo systemctl start docker
   ```

3. **Insufficient permissions**:
   ```bash
   sudo docker-compose up -d
   ```

4. **Memory issues**: 
   ```bash
   docker system prune  # Free up disk space
   ```

### Server Running But Unreachable

**Symptoms**: `curl: (7) Failed to connect to localhost port 3000`

**Diagnosis**:
```bash
# Check if server is listening
netstat -tulpn | grep 3000

# Check firewall
sudo ufw status

# Test from inside container
docker exec beacon-server curl localhost:3000/api/health
```

**Solutions**:
1. **Firewall blocking**: 
   ```bash
   sudo ufw allow 3000
   ```

2. **Wrong interface binding**: Server might be binding to 127.0.0.1 instead of 0.0.0.0
   - Check server logs for binding address
   - Ensure Docker port mapping is correct

3. **Docker network issues**:
   ```bash
   docker-compose down
   docker network prune
   docker-compose up -d
   ```

### High CPU/Memory Usage

**Symptoms**: Server becomes slow or unresponsive

**Diagnosis**:
```bash
# Check resource usage
docker stats beacon-server

# Check connected devices
curl http://localhost:3000/api/devices
```

**Solutions**:
1. **Too many devices**: Current server is optimized for ~100 devices
   - Scale server horizontally
   - Implement device connection limits

2. **Memory leak**: 
   ```bash
   docker-compose restart  # Quick fix
   ```
   - Check server logs for errors
   - Monitor memory usage over time

3. **Signal spam**: Device sending too many signals
   - Check signal history: `curl http://localhost:3000/api/signals`
   - Implement rate limiting on problematic devices

## Device Connection Issues

### Device Won't Connect to WiFi

**Symptoms**: LED blinks fast (200ms), serial output shows WiFi connection failure

**Diagnosis**: Check serial monitor output
```
Connecting to WiFi: YourNetwork
....................
WiFi connection failed!
```

**Solutions**:
1. **Check credentials**: 
   ```bash
   ./scripts/flash_firmware.py --config
   ```
   - Verify SSID spelling (case sensitive)
   - Check password (no spaces, special characters)

2. **Network compatibility**:
   - ESP8266 only supports 2.4GHz networks
   - WPA2 Personal (WPA/WPA2-PSK) supported
   - WPA3, WEP, and Enterprise networks may not work

3. **Signal strength**: Move device closer to router
   ```cpp
   // Add to firmware for debugging
   Serial.println(WiFi.RSSI());  // Signal strength
   ```

4. **Router issues**:
   - Restart router
   - Check if MAC address filtering is enabled
   - Verify DHCP pool has available addresses

5. **Firmware flash corruption**: Re-flash firmware
   ```bash
   ./scripts/flash_firmware.py --port /dev/ttyUSB0
   ```

### Device Connects to WiFi But Not Server

**Symptoms**: LED blinks medium speed (500ms), WiFi connects but WebSocket fails

**Serial Output**:
```
WiFi connected! IP: 192.168.1.100
Connecting to WebSocket: localhost:3000
WebSocket connection failed!
```

**Solutions**:
1. **Server not running**: 
   ```bash
   ./scripts/deploy_server.sh
   ```

2. **Wrong server address**:
   - Check device configuration
   - If using `localhost`, device must be on same machine as server
   - Use server's IP address: `192.168.1.50:3000`

3. **Network routing**: 
   ```bash
   # Test from device network
   ping <server-ip>
   telnet <server-ip> 3000
   ```

4. **Firewall blocking WebSocket**:
   ```bash
   sudo ufw allow 3000
   ```

5. **DNS resolution**: Use IP address instead of hostname

### Device Connects But Doesn't Register

**Symptoms**: WebSocket connects but device doesn't appear in dashboard

**Serial Output**:
```
WebSocket Connected to: ws://localhost:3000/ws
(No registration confirmation)
```

**Solutions**:
1. **Check server logs**:
   ```bash
   docker logs beacon-server
   ```

2. **JSON parsing error**: Check firmware message format

3. **Server overloaded**: Restart server
   ```bash
   docker-compose restart
   ```

4. **Device ID conflict**: Each device needs unique ID
   - Check multiple devices aren't using same ID
   - Device ID is generated from chip ID (should be unique)

## Signal Broadcasting Issues

### Button Press Not Detected

**Symptoms**: Button press doesn't trigger signal, no serial output

**Solutions**:
1. **Check wiring**: 
   - Button: One side to GPIO0, other to GND
   - Ensure good connections
   - Test continuity with multimeter

2. **Button debouncing**: 
   - Use better quality button
   - Add hardware debouncing (100nF capacitor)

3. **Firmware issue**: Check serial output for button events
   ```cpp
   Serial.println("Button pressed!");  // Should appear when pressed
   ```

### Signals Not Broadcasting to Other Devices

**Symptoms**: Button press detected, but other devices don't respond

**Solutions**:
1. **Check device registration**: All devices must be connected
   - Verify in dashboard: http://localhost:3000
   - Check device count matches physical devices

2. **WebSocket connection issues**:
   - Restart all devices
   - Check server logs for disconnection events

3. **Network issues**: 
   - All devices on same network
   - No network isolation between devices and server

4. **Signal rate limiting**: Don't press buttons too rapidly
   - Wait 1 second between presses
   - Check server logs for rate limiting messages

### LED/Buzzer Not Working

**Symptoms**: Device receives signals (shows in logs) but no visual/audio output

**Solutions**:
1. **Check wiring**:
   ```
   LED: Anode → 220Ω resistor → GPIO2, Cathode → GND
   Buzzer: Positive → GPIO14, Negative → GND
   ```

2. **Component issues**:
   - Test LED with 3V battery
   - Test buzzer with 3V battery
   - Check resistor value (220Ω for LED)

3. **GPIO pin conflicts**: 
   - GPIO0: Boot mode (button okay)
   - GPIO2: Boot mode (LED okay, but affects boot if pulled low)
   - GPIO15: Boot mode (avoid)

4. **Power supply**: 
   - Use USB power, not just serial adapter
   - Check 3.3V output is stable

## Development and Flashing Issues

### PlatformIO Installation Issues

**Symptoms**: `pio: command not found` or installation errors

**Solutions**:
1. **Install PlatformIO**:
   ```bash
   pip install platformio
   
   # Or use installer script
   curl -fsSL https://raw.githubusercontent.com/platformio/platformio-core-installer/master/get-platformio.py -o get-platformio.py
   python get-platformio.py
   ```

2. **PATH issues**: 
   ```bash
   export PATH=$PATH:~/.local/bin
   echo 'export PATH=$PATH:~/.local/bin' >> ~/.bashrc
   ```

3. **Python version**: PlatformIO requires Python 3.6+
   ```bash
   python --version
   pip --version
   ```

### Firmware Upload Fails

**Symptoms**: `Failed to connect`, `Timed out waiting for packet header`

**Solutions**:
1. **USB driver issues**:
   - Install CH340 drivers (most NodeMCU boards)
   - Install CP2102 drivers (some boards)
   - On Linux: Add user to dialout group
     ```bash
     sudo usermod -a -G dialout $USER
     # Log out and back in
     ```

2. **Wrong port**: 
   ```bash
   # List available ports
   pio device list
   
   # Use correct port
   ./scripts/flash_firmware.py --port /dev/ttyUSB0
   ```

3. **Boot mode**: Put ESP8266 in flash mode
   - Hold BOOT button while pressing RESET
   - Or hold GPIO0 low during power-on

4. **USB cable**: Use data cable, not charge-only cable

5. **Baud rate**: Try slower upload speed
   ```ini
   # In platformio.ini
   upload_speed = 115200  # Instead of 921600
   ```

### Library/Dependency Issues

**Symptoms**: Compilation errors about missing libraries

**Solutions**:
1. **PlatformIO automatic**: Dependencies should install automatically
   ```bash
   cd firmware
   pio lib install
   ```

2. **Arduino IDE**: Install libraries manually
   - ArduinoJson by Benoit Blanchon
   - WebSockets by Markus Sattler

3. **Version conflicts**: 
   ```bash
   pio lib update  # Update all libraries
   ```

4. **Clean build**:
   ```bash
   pio run --target clean
   pio run
   ```

## Network and Connectivity Issues

### WiFi Network Isolation

**Symptoms**: Devices connect to WiFi but can't reach server

**Solutions**:
1. **Check AP/Client isolation**: 
   - Disable "AP Isolation" in router settings
   - Disable "Client Isolation" 
   - Enable "Inter-VLAN routing" if using VLANs

2. **Guest network**: Don't use guest networks (often isolated)

3. **Corporate networks**: May block device-to-device communication

### Firewall Issues

**Symptoms**: Connection timeouts, packets dropped

**Solutions**:
1. **Linux UFW**:
   ```bash
   sudo ufw allow 3000
   sudo ufw reload
   ```

2. **Windows Firewall**: Add exception for port 3000

3. **Router firewall**: Check router's security settings

4. **ISP blocking**: Some ISPs block certain ports

### DNS Resolution

**Symptoms**: Can't connect using hostnames, IP addresses work

**Solutions**:
1. **Use IP addresses** instead of hostnames in device config

2. **DNS server issues**: 
   ```cpp
   // Add to WiFi setup
   IPAddress primaryDNS(8, 8, 8, 8);    // Google DNS
   IPAddress secondaryDNS(1, 1, 1, 1);  // Cloudflare DNS
   WiFi.config(local_IP, gateway, subnet, primaryDNS, secondaryDNS);
   ```

## Performance Issues

### Slow Signal Propagation

**Symptoms**: Signals take >1 second to reach other devices

**Solutions**:
1. **Network latency**: 
   - Use wired connection for server
   - Reduce WiFi interference
   - Use 5GHz network for server (devices stay on 2.4GHz)

2. **Server performance**: 
   - Monitor CPU/memory usage
   - Restart server if needed
   - Scale horizontally for >100 devices

3. **WebSocket buffering**: 
   - Check server logs for message queues
   - Ensure devices send heartbeats regularly

### Memory Issues on ESP8266

**Symptoms**: Device resets randomly, heap corruption errors

**Solutions**:
1. **Reduce memory usage**:
   ```cpp
   // Reduce buffer sizes
   DynamicJsonDocument doc(256);  // Instead of 1024
   ```

2. **Heap fragmentation**: 
   - Avoid frequent malloc/free
   - Use static buffers where possible

3. **Stack overflow**: 
   - Reduce recursion
   - Minimize local variables in functions

4. **Watchdog timer**: Add yield() calls in loops
   ```cpp
   while(condition) {
     // Long-running code
     yield();  // Let system tasks run
   }
   ```

## Advanced Troubleshooting

### Packet Capture

Use Wireshark to analyze network traffic:

1. **Capture WebSocket traffic**: Filter by `websocket`
2. **Check HTTP requests**: Filter by `http`
3. **DNS issues**: Filter by `dns`

### Server Debug Mode

Enable debug logging:

```bash
# Set environment variable
docker run -e LOG_LEVEL=DEBUG -p 3000:3000 beacon-server
```

### Device Serial Debugging

Add debug output to firmware:

```cpp
#define DEBUG 1

#if DEBUG
  #define DEBUG_PRINT(x) Serial.print(x)
  #define DEBUG_PRINTLN(x) Serial.println(x)
#else
  #define DEBUG_PRINT(x)
  #define DEBUG_PRINTLN(x)
#endif
```

### System Resource Monitoring

Monitor system resources:

```bash
# Server resources
docker stats beacon-server

# System resources  
htop

# Network connections
netstat -tulpn | grep 3000
```

## Getting Help

### Log Collection

When reporting issues, include:

1. **Server logs**:
   ```bash
   docker logs beacon-server > server.log 2>&1
   ```

2. **Device serial output**: Copy from serial monitor

3. **System information**:
   ```bash
   docker version
   python --version  
   pio --version
   uname -a
   ```

4. **Network configuration**:
   ```bash
   ip addr show
   route -n
   ```

### Issue Templates

**Device Connection Issue**:
- Device model (NodeMCU, Wemos D1, etc.)
- WiFi network type (WPA2, open, etc.)
- Server deployment method (Docker, manual)
- Complete serial monitor output
- Server dashboard screenshot

**Signal Broadcasting Issue**:
- Number of devices affected
- Device registration status
- Server logs during issue
- Network topology diagram

**Performance Issue**:
- Number of connected devices
- Signal rate (signals per minute)
- Server resource usage
- Network latency measurements

### Community Support

- GitHub Issues: Bug reports and feature requests
- Discussions: General questions and help
- Documentation: Updates and improvements

---

**Still having issues?** Open a GitHub issue with detailed logs and system information.