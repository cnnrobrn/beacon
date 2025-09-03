#!/usr/bin/env python3

"""
Alternative server startup script that runs the beacon server directly with Python
instead of requiring Docker.
"""

import os
import sys
import subprocess
import signal
import time
from pathlib import Path

def check_virtual_env():
    """Check if we're in the virtual environment"""
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("❌ Virtual environment not activated!")
        print("Please run: source venv/bin/activate")
        return False
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import websockets
        print("✅ All dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def start_server():
    """Start the beacon server using uvicorn"""
    script_dir = Path(__file__).parent
    server_dir = script_dir.parent / "server"
    
    if not server_dir.exists():
        print(f"❌ Server directory not found: {server_dir}")
        return False
    
    server_file = server_dir / "beacon_server.py"
    if not server_file.exists():
        print(f"❌ Server file not found: {server_file}")
        return False
    
    print("🚀 Starting Beacon Server...")
    print("==========================")
    
    # Change to server directory
    os.chdir(server_dir)
    
    try:
        # Start the server using uvicorn
        cmd = [
            sys.executable, "-m", "uvicorn",
            "beacon_server:app",
            "--host", "0.0.0.0",
            "--port", "3000",
            "--log-level", "info",
            "--reload"
        ]
        
        print(f"🔨 Running: {' '.join(cmd)}")
        print("📍 Working directory:", os.getcwd())
        print()
        
        # Start the server process
        process = subprocess.Popen(cmd)
        
        print("✅ Beacon Server is starting...")
        print()
        print("🌐 Dashboard: http://localhost:3000")
        print("📡 WebSocket: ws://localhost:3000/ws")
        print("🔧 API: http://localhost:3000/api")
        print()
        print("📋 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Wait for the process and handle Ctrl+C
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping server...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print("⚡ Force killing server...")
                process.kill()
            print("👋 Server stopped")
            
        return True
        
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        return False

def main():
    print("🚀 Beacon Server Startup Script (Python)")
    print("========================================")
    
    # Check virtual environment
    if not check_virtual_env():
        return 1
    
    # Check dependencies
    if not check_dependencies():
        return 1
    
    # Start the server
    if not start_server():
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())