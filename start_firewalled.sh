#!/bin/bash

# Start native API with firewall rules to block outbound internet connections
# This uses macOS's built-in packet filter (pfctl)

echo "Setting up firewall rules to block outbound connections..."

# Create a temporary pf rules file
cat > /tmp/llm-api-pf.conf << 'EOF'
# Block outbound connections for the API process
block out proto {tcp udp} from any to any
pass in proto tcp from any to any port 8000
pass out proto tcp from any to 127.0.0.1
pass out proto tcp from any to ::1
EOF

# Load the firewall rules
sudo pfctl -f /tmp/llm-api-pf.conf
sudo pfctl -e

echo "Firewall rules loaded. Starting API..."

# Set environment variables to prevent internet access
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export HF_DATASETS_OFFLINE=1
export HF_HUB_DISABLE_TELEMETRY=1
export HF_HUB_DISABLE_SYMLINKS_WARNING=1

# Start the API
source ~/miniconda3/etc/profile.d/conda.sh
conda activate llm-env
python native_api.py 