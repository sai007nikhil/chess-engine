#!/bin/bash
# Script to start the chess engine web interface

echo "🚀 Starting Chess Engine Web Interface..."

# Check if server is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "⚠️  Backend server is not running!"
    echo "Starting backend server..."
    python3 -m uvicorn server.main:app --reload --host 0.0.0.0 --port 8000 &
    SERVER_PID=$!
    sleep 3
fi

# Check if server is healthy
if curl -s http://localhost:8000/health | grep -q "healthy"; then
    echo "✅ Backend server is running"
else
    echo "❌ Backend server health check failed"
    exit 1
fi

# Start web UI
echo "🌐 Starting web UI on http://localhost:3000..."
cd web && npm run dev