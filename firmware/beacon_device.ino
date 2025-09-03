#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WebSocketsClient.h>
#include <ArduinoJson.h>
#include <EEPROM.h>

#define BUTTON_PIN 0
#define LED_PIN 2
#define BUZZER_PIN 14

#define EEPROM_SIZE 512
#define WIFI_SSID_ADDR 0
#define WIFI_PASS_ADDR 32
#define SERVER_ADDR 64
#define DEVICE_ID_ADDR 96

const char* DEFAULT_WIFI_SSID = "YOUR_WIFI_SSID";
const char* DEFAULT_WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* DEFAULT_SERVER_HOST = "beacon-server.com";
const int DEFAULT_SERVER_PORT = 3000;

enum DeviceState {
  DISCONNECTED,
  CONNECTING,
  CONNECTED,
  SIGNALING
};

class BeaconDevice {
private:
  WebSocketsClient webSocket;
  WiFiClient wifiClient;
  HTTPClient httpClient;
  
  String deviceId;
  String wifiSSID;
  String wifiPassword;
  String serverHost;
  int serverPort;
  
  DeviceState currentState;
  unsigned long lastHeartbeat;
  unsigned long lastButtonPress;
  bool buttonPressed;
  bool lastButtonState;
  
  static const unsigned long HEARTBEAT_INTERVAL = 30000;
  static const unsigned long DEBOUNCE_DELAY = 50;
  static const unsigned long RECONNECT_DELAY = 5000;
  
public:
  BeaconDevice() {
    currentState = DISCONNECTED;
    lastHeartbeat = 0;
    lastButtonPress = 0;
    buttonPressed = false;
    lastButtonState = HIGH;
    serverPort = DEFAULT_SERVER_PORT;
  }
  
  void begin() {
    Serial.begin(115200);
    Serial.println("Beacon Device Starting...");
    
    pinMode(BUTTON_PIN, INPUT_PULLUP);
    pinMode(LED_PIN, OUTPUT);
    pinMode(BUZZER_PIN, OUTPUT);
    
    digitalWrite(LED_PIN, HIGH);
    digitalWrite(BUZZER_PIN, LOW);
    
    EEPROM.begin(EEPROM_SIZE);
    loadConfiguration();
    generateDeviceId();
    
    connectWiFi();
  }
  
  void loop() {
    handleButton();
    handleWiFi();
    handleWebSocket();
    handleHeartbeat();
    handleLED();
  }
  
private:
  void loadConfiguration() {
    wifiSSID = readStringFromEEPROM(WIFI_SSID_ADDR);
    wifiPassword = readStringFromEEPROM(WIFI_PASS_ADDR);
    serverHost = readStringFromEEPROM(SERVER_ADDR);
    
    if (wifiSSID.length() == 0) {
      wifiSSID = DEFAULT_WIFI_SSID;
      wifiPassword = DEFAULT_WIFI_PASS;
      serverHost = DEFAULT_SERVER_HOST;
      saveConfiguration();
    }
  }
  
  void saveConfiguration() {
    writeStringToEEPROM(WIFI_SSID_ADDR, wifiSSID);
    writeStringToEEPROM(WIFI_PASS_ADDR, wifiPassword);
    writeStringToEEPROM(SERVER_ADDR, serverHost);
    EEPROM.commit();
  }
  
  String readStringFromEEPROM(int addr) {
    String str = "";
    for (int i = 0; i < 32; i++) {
      char c = EEPROM.read(addr + i);
      if (c == 0) break;
      str += c;
    }
    return str;
  }
  
  void writeStringToEEPROM(int addr, String str) {
    for (int i = 0; i < 32; i++) {
      if (i < str.length()) {
        EEPROM.write(addr + i, str[i]);
      } else {
        EEPROM.write(addr + i, 0);
        break;
      }
    }
  }
  
  void generateDeviceId() {
    deviceId = "ESP_" + String(ESP.getChipId(), HEX);
    deviceId.toUpperCase();
  }
  
  void connectWiFi() {
    currentState = CONNECTING;
    Serial.printf("Connecting to WiFi: %s\n", wifiSSID.c_str());
    
    WiFi.mode(WIFI_STA);
    WiFi.begin(wifiSSID.c_str(), wifiPassword.c_str());
    
    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
      delay(500);
      Serial.print(".");
      attempts++;
    }
    
    if (WiFi.status() == WL_CONNECTED) {
      Serial.printf("\nWiFi connected! IP: %s\n", WiFi.localIP().toString().c_str());
      connectWebSocket();
    } else {
      Serial.println("\nWiFi connection failed!");
      currentState = DISCONNECTED;
    }
  }
  
  void connectWebSocket() {
    Serial.printf("Connecting to WebSocket: %s:%d\n", serverHost.c_str(), serverPort);
    
    webSocket.begin(serverHost, serverPort, "/ws");
    webSocket.onEvent([this](WStype_t type, uint8_t * payload, size_t length) {
      this->webSocketEvent(type, payload, length);
    });
    webSocket.setReconnectInterval(RECONNECT_DELAY);
  }
  
  void webSocketEvent(WStype_t type, uint8_t * payload, size_t length) {
    switch(type) {
      case WStype_DISCONNECTED:
        Serial.println("WebSocket Disconnected");
        currentState = DISCONNECTED;
        break;
        
      case WStype_CONNECTED:
        Serial.printf("WebSocket Connected to: %s\n", payload);
        currentState = CONNECTED;
        registerDevice();
        break;
        
      case WStype_TEXT:
        Serial.printf("Received: %s\n", payload);
        handleMessage((char*)payload);
        break;
        
      case WStype_ERROR:
        Serial.println("WebSocket Error");
        currentState = DISCONNECTED;
        break;
        
      default:
        break;
    }
  }
  
  void registerDevice() {
    DynamicJsonDocument doc(256);
    doc["type"] = "register";
    doc["deviceId"] = deviceId;
    doc["version"] = "1.0";
    doc["timestamp"] = millis();
    
    String message;
    serializeJson(doc, message);
    webSocket.sendTXT(message);
    
    Serial.printf("Device registered: %s\n", deviceId.c_str());
  }
  
  void handleMessage(const char* message) {
    DynamicJsonDocument doc(512);
    DeserializationError error = deserializeJson(doc, message);
    
    if (error) {
      Serial.println("JSON parsing failed");
      return;
    }
    
    String type = doc["type"];
    
    if (type == "signal") {
      String fromDevice = doc["fromDevice"];
      if (fromDevice != deviceId) {
        Serial.printf("Signal received from: %s\n", fromDevice.c_str());
        triggerSignalOutput();
      }
    } else if (type == "ping") {
      sendHeartbeat();
    }
  }
  
  void handleButton() {
    bool currentButtonState = digitalRead(BUTTON_PIN);
    
    if (currentButtonState != lastButtonState) {
      if (millis() - lastButtonPress > DEBOUNCE_DELAY) {
        if (currentButtonState == LOW && !buttonPressed) {
          buttonPressed = true;
          Serial.println("Button pressed!");
          sendSignal();
        } else if (currentButtonState == HIGH) {
          buttonPressed = false;
        }
        lastButtonPress = millis();
      }
    }
    
    lastButtonState = currentButtonState;
  }
  
  void sendSignal() {
    if (currentState != CONNECTED) {
      Serial.println("Not connected - cannot send signal");
      return;
    }
    
    DynamicJsonDocument doc(256);
    doc["type"] = "signal";
    doc["deviceId"] = deviceId;
    doc["timestamp"] = millis();
    
    String message;
    serializeJson(doc, message);
    webSocket.sendTXT(message);
    
    Serial.println("Signal sent!");
    triggerSignalOutput();
  }
  
  void triggerSignalOutput() {
    currentState = SIGNALING;
    
    // LED flash
    digitalWrite(LED_PIN, LOW);
    delay(100);
    digitalWrite(LED_PIN, HIGH);
    delay(100);
    digitalWrite(LED_PIN, LOW);
    delay(100);
    digitalWrite(LED_PIN, HIGH);
    
    // Buzzer beep
    for (int i = 0; i < 3; i++) {
      digitalWrite(BUZZER_PIN, HIGH);
      delay(100);
      digitalWrite(BUZZER_PIN, LOW);
      delay(100);
    }
    
    currentState = CONNECTED;
  }
  
  void handleHeartbeat() {
    if (currentState == CONNECTED && millis() - lastHeartbeat > HEARTBEAT_INTERVAL) {
      sendHeartbeat();
      lastHeartbeat = millis();
    }
  }
  
  void sendHeartbeat() {
    DynamicJsonDocument doc(256);
    doc["type"] = "heartbeat";
    doc["deviceId"] = deviceId;
    doc["timestamp"] = millis();
    
    String message;
    serializeJson(doc, message);
    webSocket.sendTXT(message);
  }
  
  void handleWiFi() {
    if (WiFi.status() != WL_CONNECTED && currentState != DISCONNECTED) {
      Serial.println("WiFi connection lost");
      currentState = DISCONNECTED;
      webSocket.disconnect();
    } else if (WiFi.status() == WL_CONNECTED && currentState == DISCONNECTED) {
      connectWebSocket();
    }
  }
  
  void handleLED() {
    static unsigned long lastBlink = 0;
    static bool ledState = false;
    
    switch (currentState) {
      case DISCONNECTED:
        // Fast blink - disconnected
        if (millis() - lastBlink > 200) {
          ledState = !ledState;
          digitalWrite(LED_PIN, ledState ? LOW : HIGH);
          lastBlink = millis();
        }
        break;
        
      case CONNECTING:
        // Medium blink - connecting
        if (millis() - lastBlink > 500) {
          ledState = !ledState;
          digitalWrite(LED_PIN, ledState ? LOW : HIGH);
          lastBlink = millis();
        }
        break;
        
      case CONNECTED:
        // Solid on - connected
        digitalWrite(LED_PIN, LOW);
        break;
        
      case SIGNALING:
        // Handled in triggerSignalOutput
        break;
    }
  }
};

BeaconDevice beacon;

void setup() {
  beacon.begin();
}

void loop() {
  beacon.loop();
}