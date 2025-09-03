#!/usr/bin/env python3

import os
import sys
import subprocess
import serial.tools.list_ports
import json
import argparse
from pathlib import Path

class FirmwareFlasher:
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.firmware_dir = self.script_dir.parent / "firmware"
        self.config_file = self.script_dir / "device_config.json"
    
    def find_esp8266_ports(self):
        """Find available ESP8266 devices"""
        ports = []
        for port in serial.tools.list_ports.comports():
            # Common ESP8266 USB-to-Serial chips
            if any(chip in port.description.lower() for chip in ['ch340', 'cp210', 'ftdi', 'arduino']):
                ports.append(port.device)
        return ports
    
    def load_config(self):
        """Load device configuration"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            return {
                "wifi_ssid": "YOUR_WIFI_SSID",
                "wifi_password": "YOUR_WIFI_PASSWORD", 
                "server_host": "beacon-server.com",
                "server_port": 3000
            }
    
    def save_config(self, config):
        """Save device configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def update_firmware_config(self, config):
        """Update the firmware with configuration values"""
        ino_file = self.firmware_dir / "beacon_device.ino"
        
        if not ino_file.exists():
            print(f"❌ Firmware file not found: {ino_file}")
            return False
        
        # Read the firmware file
        with open(ino_file, 'r') as f:
            content = f.read()
        
        # Replace configuration values
        replacements = {
            'const char* DEFAULT_WIFI_SSID = "YOUR_WIFI_SSID";': f'const char* DEFAULT_WIFI_SSID = "{config["wifi_ssid"]}";',
            'const char* DEFAULT_WIFI_PASS = "YOUR_WIFI_PASSWORD";': f'const char* DEFAULT_WIFI_PASS = "{config["wifi_password"]}";',
            'const char* DEFAULT_SERVER_HOST = "beacon-server.com";': f'const char* DEFAULT_SERVER_HOST = "{config["server_host"]}";',
            'const int DEFAULT_SERVER_PORT = 3000;': f'const int DEFAULT_SERVER_PORT = {config["server_port"]};'
        }
        
        for old, new in replacements.items():
            content = content.replace(old, new)
        
        # Write back the updated content
        with open(ino_file, 'w') as f:
            f.write(content)
        
        print("✅ Firmware configuration updated")
        return True
    
    def check_platformio(self):
        """Check if PlatformIO is installed"""
        try:
            result = subprocess.run(['pio', '--version'], 
                                  capture_output=True, text=True, check=True)
            print(f"✅ PlatformIO version: {result.stdout.strip()}")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ PlatformIO not found. Please install PlatformIO:")
            print("   pip install platformio")
            print("   or visit: https://platformio.org/install")
            return False
    
    def flash_device(self, port, config):
        """Flash firmware to device"""
        print(f"📡 Flashing device on port {port}...")
        
        # Update firmware configuration
        if not self.update_firmware_config(config):
            return False
        
        # Change to firmware directory
        old_cwd = os.getcwd()
        os.chdir(self.firmware_dir)
        
        try:
            # Build and upload firmware
            cmd = ['pio', 'run', '--target', 'upload', '--upload-port', port]
            print(f"🔨 Running: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Firmware flashed successfully!")
                print("\n📊 Device should now:")
                print("   - Connect to WiFi network")
                print("   - Register with beacon server") 
                print("   - Show solid LED when connected")
                print("   - Respond to button presses")
                return True
            else:
                print("❌ Firmware flashing failed!")
                print("STDOUT:", result.stdout)
                print("STDERR:", result.stderr)
                return False
                
        finally:
            os.chdir(old_cwd)
    
    def interactive_config(self):
        """Interactive configuration setup"""
        print("\n🔧 Device Configuration")
        print("======================")
        
        config = self.load_config()
        
        print(f"\nCurrent configuration:")
        for key, value in config.items():
            if 'password' in key.lower():
                print(f"  {key}: {'*' * len(str(value))}")
            else:
                print(f"  {key}: {value}")
        
        print("\nPress Enter to keep current value, or type new value:")
        
        config['wifi_ssid'] = input(f"WiFi SSID ({config['wifi_ssid']}): ").strip() or config['wifi_ssid']
        config['wifi_password'] = input(f"WiFi Password: ").strip() or config['wifi_password']
        config['server_host'] = input(f"Server Host ({config['server_host']}): ").strip() or config['server_host']
        
        try:
            port_input = input(f"Server Port ({config['server_port']}): ").strip()
            if port_input:
                config['server_port'] = int(port_input)
        except ValueError:
            print("Invalid port number, keeping current value")
        
        self.save_config(config)
        print("✅ Configuration saved")
        return config
    
    def main(self):
        parser = argparse.ArgumentParser(description='Flash Beacon firmware to ESP8266 devices')
        parser.add_argument('--port', help='Serial port to use')
        parser.add_argument('--config', action='store_true', help='Configure device settings')
        parser.add_argument('--list-ports', action='store_true', help='List available ports')
        parser.add_argument('--batch', action='store_true', help='Use existing config without prompts')
        
        args = parser.parse_args()
        
        print("🔥 ESP8266 Beacon Firmware Flasher")
        print("==================================")
        
        # Check PlatformIO installation
        if not self.check_platformio():
            return 1
        
        # List ports if requested
        if args.list_ports:
            ports = self.find_esp8266_ports()
            if ports:
                print("\n📱 Available ESP8266 devices:")
                for port in ports:
                    print(f"  {port}")
            else:
                print("❌ No ESP8266 devices found")
            return 0
        
        # Configure device if requested or if config file doesn't exist
        if args.config or not self.config_file.exists():
            if args.batch and self.config_file.exists():
                config = self.load_config()
            else:
                config = self.interactive_config()
        else:
            config = self.load_config()
        
        # Validate configuration
        if config['wifi_ssid'] == "YOUR_WIFI_SSID":
            print("❌ Please configure WiFi settings first using --config")
            return 1
        
        # Find port to use
        if args.port:
            port = args.port
        else:
            ports = self.find_esp8266_ports()
            if not ports:
                print("❌ No ESP8266 devices found. Please:")
                print("   - Connect ESP8266 device via USB")
                print("   - Install USB drivers for your device")
                print("   - Use --list-ports to see available devices")
                return 1
            elif len(ports) == 1:
                port = ports[0]
                print(f"📱 Using device on port: {port}")
            else:
                print(f"\n📱 Multiple devices found:")
                for i, p in enumerate(ports):
                    print(f"  {i+1}: {p}")
                
                try:
                    choice = int(input("Select device (1-{}): ".format(len(ports)))) - 1
                    if 0 <= choice < len(ports):
                        port = ports[choice]
                    else:
                        print("❌ Invalid selection")
                        return 1
                except (ValueError, KeyboardInterrupt):
                    print("\n❌ Cancelled")
                    return 1
        
        # Flash the device
        if self.flash_device(port, config):
            print(f"\n🎉 Successfully flashed device!")
            print(f"📡 Device ID will be: ESP_{hex(hash(port))[2:8].upper()}")
            print(f"🌐 Connect to server at: {config['server_host']}:{config['server_port']}")
            return 0
        else:
            return 1

if __name__ == "__main__":
    flasher = FirmwareFlasher()
    sys.exit(flasher.main())