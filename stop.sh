#!/bin/bash

echo "🛑 Stopping Hugging Face LLM Chat services..."

# Stop the React frontend
echo "🌐 Stopping React frontend..."
docker compose down

# Find and kill the native API process
echo "🔧 Stopping native API server..."
pkill -f "python native_api.py" 2>/dev/null

# Wait a moment for processes to clean up
sleep 2

echo "✅ All services stopped" 