#!/bin/bash

# COSMIC Data Fusion - Quick Start Script

echo "🌌 COSMIC Data Fusion - Quick Start"
echo "===================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Create data directory
mkdir -p data
echo "✅ Created data directory"

# Stop any existing containers
echo "🛑 Stopping any existing containers..."
docker-compose down

# Build and start services
echo "🏗️  Building and starting services..."
docker-compose up --build -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
if ! docker-compose ps | grep -q "Up"; then
    echo "❌ Services failed to start. Check logs with: docker-compose logs"
    exit 1
fi

echo "✅ All services are running!"
echo ""
echo "📊 Service Status:"
docker-compose ps
echo ""

# Wait for backend to be ready
echo "⏳ Waiting for backend API to be ready..."
max_attempts=30
attempt=0
while [ $attempt -lt $max_attempts ]; do
    if curl -s http://localhost:8000/ > /dev/null 2>&1; then
        echo "✅ Backend API is ready!"
        break
    fi
    attempt=$((attempt + 1))
    sleep 2
done

if [ $attempt -eq $max_attempts ]; then
    echo "❌ Backend API failed to start. Check logs with: docker-compose logs backend"
    exit 1
fi

echo ""
echo "🎉 COSMIC Data Fusion is ready!"
echo ""
echo "Access the application:"
echo "  📱 Web Interface: http://localhost:8501"
echo "  📚 API Documentation: http://localhost:8000/docs"
echo "  🔌 API Base: http://localhost:8000"
echo ""
echo "Quick commands:"
echo "  View logs:     docker-compose logs -f"
echo "  Stop services: docker-compose down"
echo "  Restart:       docker-compose restart"
echo ""
echo "Enjoy exploring the cosmos! 🌌✨"
