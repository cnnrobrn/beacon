#!/bin/bash

# Beacon Server Deployment Script

set -e

echo "🚀 Beacon Server Deployment Script"
echo "=================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Navigate to server directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_DIR="$(dirname "$SCRIPT_DIR")/server"

if [ ! -d "$SERVER_DIR" ]; then
    echo "❌ Server directory not found: $SERVER_DIR"
    exit 1
fi

cd "$SERVER_DIR"

echo "📁 Current directory: $(pwd)"

# Build and start the server
echo "🔨 Building Docker image..."
docker-compose build

echo "🚀 Starting Beacon Server..."
docker-compose up -d

# Wait for the server to be ready
echo "⏳ Waiting for server to be ready..."
sleep 5

# Check if server is running
if docker-compose ps | grep -q "beacon-server.*Up"; then
    echo "✅ Beacon Server is running!"
    echo ""
    echo "🌐 Access the dashboard at: http://localhost:3000"
    echo "📡 WebSocket endpoint: ws://localhost:3000/ws"
    echo "🔧 API base URL: http://localhost:3000/api"
    echo ""
    echo "📊 To view logs: docker-compose logs -f"
    echo "🛑 To stop server: docker-compose down"
    echo "🔄 To restart: docker-compose restart"
else
    echo "❌ Failed to start Beacon Server"
    echo "Checking logs..."
    docker-compose logs
    exit 1
fi