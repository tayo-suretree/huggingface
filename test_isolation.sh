#!/bin/bash

# Test script to verify network isolation of the native API

echo "🔍 Testing network isolation..."

# Test 1: Check if API is running
echo "1. Checking API health..."
if curl -s http://localhost:8000/health > /dev/null; then
    echo "   ✅ API is running and accessible"
else
    echo "   ❌ API is not accessible"
    exit 1
fi

# Test 2: Check for outbound connections
echo "2. Checking for outbound connections..."
OUTBOUND_CONNECTIONS=$(lsof -i -P | grep python | grep -v ":8000" | wc -l)
if [ $OUTBOUND_CONNECTIONS -eq 0 ]; then
    echo "   ✅ No outbound connections detected"
else
    echo "   ⚠️  Found $OUTBOUND_CONNECTIONS outbound connection(s)"
    lsof -i -P | grep python | grep -v ":8000"
fi

# Test 3: Test API functionality
echo "3. Testing API functionality..."
RESPONSE=$(curl -s -X POST http://localhost:8000/chat \
    -H "Content-Type: application/json" \
    -d '{"message": "Say hello briefly", "model": "Qwen/Qwen3-4B-Base"}' \
    | jq -r '.response' | head -c 50)

if [ ! -z "$RESPONSE" ]; then
    echo "   ✅ API responded: ${RESPONSE}..."
else
    echo "   ❌ API did not respond"
fi

# Test 4: Check environment variables in tmux session
echo "4. Checking environment variables..."
ENV_CHECK=$(tmux capture-pane -t llm-api:api -p | grep -E "HF_HUB_OFFLINE|TRANSFORMERS_OFFLINE" | head -1)
if [ ! -z "$ENV_CHECK" ]; then
    echo "   ✅ Offline environment variables are set"
else
    echo "   ⚠️  Offline environment variables not visible in output"
fi

echo ""
echo "🎉 Network isolation test completed!"
echo "📱 Frontend: http://localhost:3000"
echo "🔧 API: http://localhost:8000"
echo ""
echo "To view the API session: tmux attach-session -t llm-api"
echo "To stop everything: ./stop.sh" 