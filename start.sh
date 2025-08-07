#!/bin/bash

# Start script for Hugging Face LLM Chat with Metal acceleration

echo "🚀 Starting Hugging Face LLM Chat with Metal acceleration..."

# Check if conda environment is activated
if [[ "$CONDA_DEFAULT_ENV" != "llm-env" ]]; then
    echo "❌ Please activate the llm-env conda environment first:"
    echo "   conda activate llm-env"
    exit 1
fi

# Check if required packages are installed
echo "📦 Checking dependencies..."
python -c "import torch, transformers, flask, flask_cors" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Missing dependencies. Installing..."
    pip install -r native_requirements.txt
fi

# Set environment variables to prevent outbound internet connections
echo "🔒 Setting up network isolation..."
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export HF_HUB_DISABLE_TELEMETRY=1
export HF_HUB_DISABLE_SYMLINKS_WARNING=1

# Start the native API server in the background
echo "🔧 Starting native API server with Metal acceleration..."
python native_api.py &
API_PID=$!

# Wait a moment for the API to start
sleep 3

# Check if API is running
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Native API server started successfully"
else
    echo "❌ Failed to start API server"
    kill $API_PID 2>/dev/null
    exit 1
fi

# Start the React frontend in Docker
echo "🌐 Starting React frontend..."
docker compose up -d react-frontend

# Wait for frontend to be ready
echo "⏳ Waiting for frontend to be ready..."
sleep 5

# Check if frontend is running
if curl -s http://localhost:3000 > /dev/null; then
    echo "✅ React frontend started successfully"
else
    echo "⚠️  Frontend may still be starting up..."
fi

echo ""
echo "🎉 Hugging Face LLM Chat is now running!"
echo ""
echo "📱 Frontend: http://localhost:3000"
echo "🔧 API: http://localhost:8000"
echo "📊 Health Check: http://localhost:8000/health"
echo ""
echo "💡 The API is running natively with Metal acceleration for optimal performance on your M4 Mac Studio!"
echo ""
echo "🛑 To stop the services:"
echo "   ./stop.sh"
echo ""

# Keep the script running and handle cleanup on exit
trap 'echo ""; echo "🛑 Stopping services..."; kill $API_PID 2>/dev/null; docker compose down; echo "✅ Services stopped"; exit 0' INT TERM

# Wait for the API process
wait $API_PID 