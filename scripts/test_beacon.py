#!/usr/bin/env python3

import asyncio
import websockets
import json
import time
import argparse
import sys
from typing import Optional

class BeaconTester:
    def __init__(self, server_host: str = "localhost", server_port: int = 3000):
        self.server_host = server_host
        self.server_port = server_port
        self.device_id = f"TEST_{int(time.time())}"
        self.websocket: Optional[websockets.WebSocketServerProtocol] = None
        self.connected = False
        
    async def connect(self):
        """Connect to beacon server"""
        try:
            uri = f"ws://{self.server_host}:{self.server_port}/ws"
            print(f"🔌 Connecting to {uri}...")
            
            self.websocket = await websockets.connect(uri)
            self.connected = True
            
            # Register device
            await self.send_message({
                "type": "register",
                "deviceId": self.device_id,
                "version": "1.0",
                "timestamp": time.time()
            })
            
            print(f"✅ Connected as device: {self.device_id}")
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from beacon server"""
        if self.websocket:
            await self.websocket.close()
            self.connected = False
            print("🔌 Disconnected")
    
    async def send_message(self, message: dict):
        """Send message to server"""
        if self.websocket and self.connected:
            try:
                await self.websocket.send(json.dumps(message))
                return True
            except Exception as e:
                print(f"❌ Send failed: {e}")
                return False
        return False
    
    async def listen_for_messages(self):
        """Listen for incoming messages"""
        try:
            while self.connected and self.websocket:
                message = await self.websocket.recv()
                data = json.loads(message)
                await self.handle_message(data)
        except websockets.exceptions.ConnectionClosed:
            print("🔌 Connection closed by server")
            self.connected = False
        except Exception as e:
            print(f"❌ Listen error: {e}")
            self.connected = False
    
    async def handle_message(self, data: dict):
        """Handle incoming message"""
        msg_type = data.get("type")
        
        if msg_type == "registration_confirmed":
            print(f"✅ Registration confirmed: {data.get('device_id')}")
            
        elif msg_type == "signal":
            from_device = data.get("fromDevice")
            timestamp = data.get("timestamp")
            print(f"📡 Signal received from {from_device} at {time.ctime(timestamp)}")
            
        elif msg_type == "ping":
            print("🏓 Ping received")
            await self.send_heartbeat()
            
        elif msg_type == "error":
            print(f"❌ Server error: {data.get('message')}")
            
        else:
            print(f"❓ Unknown message type: {msg_type}")
    
    async def send_signal(self):
        """Send a beacon signal"""
        message = {
            "type": "signal",
            "deviceId": self.device_id,
            "timestamp": time.time()
        }
        
        if await self.send_message(message):
            print(f"📡 Signal sent from {self.device_id}")
            return True
        return False
    
    async def send_heartbeat(self):
        """Send heartbeat to server"""
        message = {
            "type": "heartbeat",
            "deviceId": self.device_id,
            "timestamp": time.time()
        }
        
        if await self.send_message(message):
            print(f"💓 Heartbeat sent")
            return True
        return False
    
    async def interactive_mode(self):
        """Interactive testing mode"""
        print("\n🎮 Interactive Mode")
        print("==================")
        print("Commands:")
        print("  s - Send signal")
        print("  h - Send heartbeat") 
        print("  q - Quit")
        print("\nPress Enter after each command...\n")
        
        # Start listening task
        listen_task = asyncio.create_task(self.listen_for_messages())
        
        try:
            while self.connected:
                try:
                    command = input("Command (s/h/q): ").strip().lower()
                    
                    if command == 's':
                        await self.send_signal()
                    elif command == 'h':
                        await self.send_heartbeat()
                    elif command == 'q':
                        print("👋 Quitting...")
                        break
                    else:
                        print("❓ Unknown command. Use s, h, or q")
                        
                except KeyboardInterrupt:
                    print("\n👋 Interrupted")
                    break
                except EOFError:
                    print("\n👋 EOF")
                    break
                    
        finally:
            listen_task.cancel()
            try:
                await listen_task
            except asyncio.CancelledError:
                pass
    
    async def automated_test(self):
        """Run automated tests"""
        print("\n🧪 Running Automated Tests")
        print("==========================")
        
        # Start listening task
        listen_task = asyncio.create_task(self.listen_for_messages())
        
        try:
            # Test 1: Send heartbeat
            print("\n📝 Test 1: Heartbeat")
            success = await self.send_heartbeat()
            print(f"   Result: {'✅ PASS' if success else '❌ FAIL'}")
            await asyncio.sleep(1)
            
            # Test 2: Send signal
            print("\n📝 Test 2: Signal broadcast")
            success = await self.send_signal()
            print(f"   Result: {'✅ PASS' if success else '❌ FAIL'}")
            await asyncio.sleep(2)
            
            # Test 3: Multiple rapid signals
            print("\n📝 Test 3: Rapid signals (5 signals)")
            for i in range(5):
                success = await self.send_signal()
                if success:
                    print(f"   Signal {i+1}: ✅")
                else:
                    print(f"   Signal {i+1}: ❌")
                await asyncio.sleep(0.5)
            
            print("\n🎉 Automated tests completed!")
            
        finally:
            listen_task.cancel()
            try:
                await listen_task
            except asyncio.CancelledError:
                pass
    
    async def stress_test(self, duration: int = 30):
        """Run stress test"""
        print(f"\n💪 Running Stress Test ({duration} seconds)")
        print("==========================================")
        
        # Start listening task
        listen_task = asyncio.create_task(self.listen_for_messages())
        
        signal_count = 0
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration:
                success = await self.send_signal()
                if success:
                    signal_count += 1
                    if signal_count % 10 == 0:
                        print(f"   Sent {signal_count} signals...")
                await asyncio.sleep(0.1)  # 10 signals per second
                
            elapsed = time.time() - start_time
            rate = signal_count / elapsed
            
            print(f"\n📊 Stress Test Results:")
            print(f"   Duration: {elapsed:.1f} seconds")
            print(f"   Signals sent: {signal_count}")
            print(f"   Rate: {rate:.1f} signals/second")
            
        finally:
            listen_task.cancel()
            try:
                await listen_task
            except asyncio.CancelledError:
                pass

def main():
    parser = argparse.ArgumentParser(description='Test Beacon server connectivity and functionality')
    parser.add_argument('--host', default='localhost', help='Server host (default: localhost)')
    parser.add_argument('--port', type=int, default=3000, help='Server port (default: 3000)')
    parser.add_argument('--mode', choices=['interactive', 'auto', 'stress'], 
                       default='interactive', help='Test mode (default: interactive)')
    parser.add_argument('--duration', type=int, default=30, 
                       help='Stress test duration in seconds (default: 30)')
    
    args = parser.parse_args()
    
    async def run_test():
        tester = BeaconTester(args.host, args.port)
        
        # Connect to server
        if not await tester.connect():
            return 1
        
        try:
            if args.mode == 'interactive':
                await tester.interactive_mode()
            elif args.mode == 'auto':
                await tester.automated_test()
            elif args.mode == 'stress':
                await tester.stress_test(args.duration)
                
        except KeyboardInterrupt:
            print("\n👋 Test interrupted")
        finally:
            await tester.disconnect()
        
        return 0
    
    # Run the async function
    return asyncio.run(run_test())

if __name__ == "__main__":
    sys.exit(main())