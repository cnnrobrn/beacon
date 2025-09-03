# Beacon System - Software Requirements Document

## 1. Overview

### 1.1 Purpose
The Beacon System is a distributed notification network that allows any ESP8266-based device to broadcast signals to all other connected devices in the network via WiFi connectivity.

### 1.2 Scope
This document covers software requirements for:
- ESP8266 device firmware
- Cloud-based server infrastructure
- Communication protocols between devices and servers

## 2. System Architecture

### 2.1 High-Level Architecture
```
[ESP8266 Beacon] --WiFi--> [Cloud Server] --WiFi--> [ESP8266 Beacon]
[ESP8266 Beacon] --WiFi--> [Cloud Server] --WiFi--> [ESP8266 Beacon]
[ESP8266 Beacon] --WiFi--> [Cloud Server] --WiFi--> [ESP8266 Beacon]
```

### 2.2 Components
- **Beacon Device**: ESP8266 controller with button input and signal output capability
- **Cloud Server**: Central hub for message routing and device management
- **Communication Layer**: WiFi-based protocol for device-server communication

## 3. Functional Requirements

### 3.1 Core Functionality
- **FR-001**: When a button is pressed on any beacon device, all other connected beacon devices must receive and respond to the signal
- **FR-002**: The system must support an unlimited number of beacon devices
- **FR-003**: Signal propagation must occur in real-time (sub-second latency)
- **FR-004**: Devices must automatically reconnect after network interruptions

### 3.2 Device Registration
- **FR-005**: Beacon devices must automatically register with the cloud server upon first connection
- **FR-006**: Each device must maintain a unique identifier
- **FR-007**: Devices must periodically send heartbeat signals to maintain connection status

### 3.3 Signal Broadcasting
- **FR-008**: Button press events must be transmitted to the cloud server immediately
- **FR-009**: Cloud server must broadcast received signals to all registered devices except the originator
- **FR-010**: Devices must provide visual/audio confirmation when receiving signals

## 4. ESP8266 Device Requirements

### 4.1 Hardware Interface
- **DR-001**: Monitor button input with debouncing logic
- **DR-002**: Provide output mechanism (LED, buzzer, or both) for signal indication
- **DR-003**: Support WiFi connectivity

### 4.2 Firmware Functionality
- **DR-004**: Implement WiFi connection management with automatic reconnection
- **DR-005**: Handle button press detection and debouncing
- **DR-006**: Establish and maintain persistent connection to cloud server
- **DR-007**: Send button press events to server via HTTP/WebSocket
- **DR-008**: Listen for incoming signals from server
- **DR-009**: Execute signal output when receiving broadcast messages
- **DR-010**: Implement device configuration via WiFi captive portal or hardcoded settings

### 4.3 Device States
- **DR-011**: **Disconnected**: Device not connected to WiFi or server
- **DR-012**: **Connecting**: Device attempting to establish connections
- **DR-013**: **Connected**: Device online and ready to send/receive signals
- **DR-014**: **Signaling**: Device actively broadcasting or receiving a signal

### 4.4 Configuration Management
- **DR-015**: Store WiFi credentials in non-volatile memory
- **DR-016**: Store server endpoint configuration
- **DR-017**: Support configuration reset functionality

## 5. Cloud Server Requirements

### 5.1 Server Architecture
- **SR-001**: Implement RESTful API for device registration and management
- **SR-002**: Support WebSocket connections for real-time communication
- **SR-003**: Maintain active device registry with connection status
- **SR-004**: Provide horizontal scalability for increased device loads

### 5.2 Device Management
- **SR-005**: Accept device registration requests with unique device IDs
- **SR-006**: Track device connection status and last-seen timestamps
- **SR-007**: Remove inactive devices after configurable timeout period
- **SR-008**: Provide device listing and status API endpoints

### 5.3 Message Broadcasting
- **SR-009**: Receive button press events from devices
- **SR-010**: Broadcast signals to all connected devices except sender
- **SR-011**: Implement message queuing for offline devices
- **SR-012**: Log all signal events with timestamps and device IDs

### 5.4 API Endpoints
- **SR-013**: `POST /api/devices/register` - Device registration
- **SR-014**: `POST /api/devices/heartbeat` - Device status update
- **SR-015**: `POST /api/signal` - Signal broadcast trigger
- **SR-016**: `GET /api/devices` - List registered devices
- **SR-017**: `WebSocket /ws` - Real-time device communication

## 6. Communication Protocol

### 6.1 Device-to-Server Messages
- **CP-001**: **Registration**: `{"type": "register", "deviceId": "unique_id", "version": "1.0"}`
- **CP-002**: **Heartbeat**: `{"type": "heartbeat", "deviceId": "unique_id", "timestamp": 1234567890}`
- **CP-003**: **Signal**: `{"type": "signal", "deviceId": "unique_id", "timestamp": 1234567890}`

### 6.2 Server-to-Device Messages
- **CP-004**: **Signal Broadcast**: `{"type": "signal", "fromDevice": "sender_id", "timestamp": 1234567890}`
- **CP-005**: **Ping**: `{"type": "ping", "timestamp": 1234567890}`
- **CP-006**: **Configuration**: `{"type": "config", "settings": {...}}`

### 6.3 Connection Management
- **CP-007**: Use WebSocket for persistent connections with fallback to HTTP polling
- **CP-008**: Implement connection timeout of 60 seconds
- **CP-009**: Support automatic reconnection with exponential backoff

## 7. Technical Specifications

### 7.1 Performance Requirements
- **TR-001**: Signal latency must not exceed 500ms end-to-end
- **TR-002**: System must support minimum 100 concurrent devices
- **TR-003**: Server must handle 1000 signals per minute
- **TR-004**: Device firmware must operate on 80MHz ESP8266 with 4MB flash

### 7.2 Network Requirements
- **TR-005**: Support 2.4GHz WiFi (802.11 b/g/n)
- **TR-006**: Implement SSL/TLS encryption for server communication
- **TR-007**: Support both static and DHCP IP addressing

### 7.3 Reliability Requirements
- **TR-008**: Device must automatically recover from network disconnections
- **TR-009**: Server must maintain 99.9% uptime
- **TR-010**: Message delivery success rate must exceed 95%

## 8. Security Requirements

### 8.1 Authentication
- **SEC-001**: Implement device authentication using unique device certificates or API keys
- **SEC-002**: Support server-side device authorization and blacklisting

### 8.2 Data Protection
- **SEC-003**: Encrypt all communications using TLS 1.2 or higher
- **SEC-004**: Implement input validation on all server endpoints
- **SEC-005**: Store device credentials securely on ESP8266

### 8.3 Network Security
- **SEC-006**: Protect against DoS attacks with rate limiting
- **SEC-007**: Implement CORS policies for web-based administration
- **SEC-008**: Log security events and failed authentication attempts

## 9. Development Requirements

### 9.1 ESP8266 Development
- **DEV-001**: Use Arduino IDE or PlatformIO development environment
- **DEV-002**: Implement using C++ with Arduino framework
- **DEV-003**: Support OTA (Over-The-Air) firmware updates
- **DEV-004**: Include debug logging capabilities

### 9.2 Server Development
- **DEV-005**: Implement using Node.js, Python, or similar platform
- **DEV-006**: Use containerization (Docker) for deployment
- **DEV-007**: Implement comprehensive logging and monitoring
- **DEV-008**: Support configuration via environment variables

### 9.3 Testing Requirements
- **DEV-009**: Unit tests for all device firmware functions
- **DEV-010**: Integration tests for server API endpoints
- **DEV-011**: Load testing for concurrent device connections
- **DEV-012**: End-to-end testing with multiple physical devices

## 10. Deployment Requirements

### 10.1 Device Deployment
- **DEP-001**: Firmware must be flashable via USB connection
- **DEP-002**: Support batch firmware updates
- **DEP-003**: Include device identification labels/QR codes

### 10.2 Server Deployment
- **DEP-004**: Deploy on cloud platform (AWS, Google Cloud, Azure)
- **DEP-005**: Implement automated backup and recovery
- **DEP-006**: Support multiple environment deployments (dev, staging, production)
- **DEP-007**: Include monitoring and alerting capabilities

## 11. Documentation Requirements

### 11.1 Technical Documentation
- **DOC-001**: Device setup and installation guide
- **DOC-002**: Server deployment and configuration guide
- **DOC-003**: API documentation with examples
- **DOC-004**: Troubleshooting and maintenance guide

### 11.2 User Documentation
- **DOC-005**: End-user operation manual
- **DOC-006**: Network configuration guide
- **DOC-007**: FAQ and common issues resolution

---

**Document Version**: 1.0  
**Last Updated**: September 2, 2025  
**Status**: Draft