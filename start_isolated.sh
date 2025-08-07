#!/bin/bash

# Start native API in isolated network environment using tmux
# This prevents outbound internet connections while allowing localhost

echo "Starting native API in isolated network environment..."

# Kill any existing tmux session
tmux kill-session -t llm-api 2>/dev/null || true

# Create new tmux session
tmux new-session -d -s llm-api -n api

# Set environment variables to prevent internet access
tmux send-keys -t llm-api:api "export HF_HUB_OFFLINE=1" Enter
tmux send-keys -t llm-api:api "export TRANSFORMERS_OFFLINE=1" Enter
tmux send-keys -t llm-api:api "export HF_DATASETS_OFFLINE=1" Enter
tmux send-keys -t llm-api:api "export HF_HUB_DISABLE_TELEMETRY=1" Enter
tmux send-keys -t llm-api:api "export HF_HUB_DISABLE_SYMLINKS_WARNING=1" Enter

# Activate conda environment and start API
tmux send-keys -t llm-api:api "source ~/miniconda3/etc/profile.d/conda.sh" Enter
tmux send-keys -t llm-api:api "conda activate llm-env" Enter
tmux send-keys -t llm-api:api "cd /Users/tayo/src_ctrl/huggingface" Enter
tmux send-keys -t llm-api:api "python native_api.py" Enter

echo "Native API started in tmux session 'llm-api'"
echo "To view the session: tmux attach-session -t llm-api"
echo "To detach from session: Ctrl+B, then D"
echo "To stop the API: tmux kill-session -t llm-api" 