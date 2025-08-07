# Hugging Face LLM React Frontend

This project provides a hybrid setup for running a React frontend that interfaces with locally installed Hugging Face language models through a native Python API with Metal acceleration.

## Architecture

- **React Frontend**: Modern chat interface running on port 3000 (Docker)
- **Native Python API**: Flask server on port 8000 with Metal acceleration (Native)
- **Metal Performance**: Optimized for Apple Silicon (M1/M2/M3/M4) with MPS
- **Model Caching**: Intelligent model loading and caching for fast responses

## ✅ Current Status

**Fully Working Setup:**
- ✅ Native Python API with Metal acceleration
- ✅ React frontend in Docker container
- ✅ Proper networking between frontend and API
- ✅ Comprehensive logging system
- ✅ GLM-4.5 models support
- ✅ MPS (Metal Performance Shaders) enabled
- ✅ Network isolation (prevents outbound internet connections)

## Prerequisites

- **macOS with Apple Silicon** (M1/M2/M3/M4) for Metal acceleration
- **Conda or Miniconda** installed
- **Docker and Docker Compose** installed
- **At least 8GB RAM** available for model loading (16GB+ recommended)
- **Internet connection** for initial model downloads
- **Python 3.8+** (handled by conda environment)

## Quick Start

### Option 1: Automated Setup (Recommended)

1. **Clone and navigate to the project directory:**
   ```bash
   cd /path/to/your/project
   ```

2. **Create and activate the conda environment:**
   ```bash
   conda create -n llm-env python=3.12
   conda activate llm-env
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r native_requirements.txt
   ```

4. **Run the automated startup script:**
   ```bash
   # Standard startup (with network isolation)
   ./start.sh
   
   # Or use tmux-based isolation for better process management
   ./start_isolated.sh
   
   # Or use firewall-based isolation (requires sudo)
   ./start_firewalled.sh
   ```

5. **Access the application:**
   - Frontend: http://localhost:3000
   - API Health Check: http://localhost:8000/health
   - API Models: http://localhost:8000/models

**Note**: The first startup may take a few minutes as Docker builds the frontend container.

6. **Verify everything is working:**
   ```bash
   # Check API health
   curl http://localhost:8000/health | jq .
   
   # Check available models
   curl http://localhost:8000/models | jq .
   
   # Check frontend is loading
   curl -s http://localhost:3000 | head -5
   ```

### Option 2: Manual Setup

1. **Set up the conda environment:**
   ```bash
   conda create -n llm-env python=3.12
   conda activate llm-env
   pip install -r native_requirements.txt
   ```

2. **Start the native API server:**
   ```bash
   python native_api.py
   ```

3. **In a new terminal, start the React frontend:**
   ```bash
   docker compose up -d react-frontend
   ```

4. **Access the application:**
   - Frontend: http://localhost:3000
   - API: http://localhost:8000

## Available Models

The system comes pre-configured with these popular models:

### **🏆 Recommended for Apple Silicon:**
- **`Qwen/Qwen3-4B-Base`** - Qwen 3 4B base model (4B params, ~2-3GB RAM) - **Best for testing**
- **`Qwen/Qwen3-8B-Base`** - Qwen 3 8B base model (8B params, ~4-6GB RAM) - **Good balance**
- **`Qwen/Qwen3-14B-Base`** - Qwen 3 14B base model (14B params, ~7-10GB RAM) - **Better performance**
- **`zai-org/GLM-4.5-Air`** - Best balance of performance and speed (106B params, 12B active)
- **`Qwen/Qwen3-30B-A3B-Instruct-2507`** - Qwen 3 30B model with A3B instruction tuning (30B params, ~15-20GB RAM)
- **`zai-org/GLM-4.5-Air-FP8`** - Quantized version for faster inference
- **`zai-org/GLM-4.5`** - Full model for maximum performance (355B params, 32B active)
- **`zai-org/GLM-4.5-FP8`** - Quantized full model

### **🔧 Standard Models:**
- `gpt2` - OpenAI's GPT-2 model
- `distilgpt2` - Distilled version of GPT-2 (faster, smaller)
- `microsoft/DialoGPT-medium` - Conversational AI model
- `microsoft/DialoGPT-small` - Smaller conversational model
- `microsoft/DialoGPT-large` - Larger conversational model

## Usage

1. **Select a Model**: Choose from the dropdown in the frontend (start with `zai-org/GLM-4.5-Air`)
2. **Start Chatting**: Type your message and press Enter or click Send
3. **Monitor Progress**: Watch the detailed logs for model loading progress
4. **View Responses**: The model's response will appear in the chat interface

### **First Run Expectations:**
- **Model Download**: 5-10 minutes for GLM-4.5 models (one-time)
- **Memory Usage**: ~24-32GB RAM for GLM-4.5-Air
- **Subsequent Runs**: Much faster (model cached in memory)

## API Endpoints

### GET /health
Health check endpoint
```bash
curl http://localhost:8000/health
```

### GET /models
Get available models
```bash
curl http://localhost:8000/models
```

### POST /chat
Send a message to get a response
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?", "model": "gpt2"}'
```

### POST /load-model
Preload a specific model
```bash
curl -X POST http://localhost:8000/load-model \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt2"}'
```

## Network Isolation

The system includes multiple options for network isolation to prevent outbound internet connections:

### Option 1: Environment Variables (Default)
- Uses Hugging Face's built-in offline flags
- Prevents model downloads and telemetry
- Applied automatically in `start.sh`

### Option 2: Tmux-based Isolation (Recommended)
- Uses tmux for better process management
- Sets comprehensive offline environment variables
- Easy to monitor and control
- **Usage:** `./start_isolated.sh`

### Option 3: Firewall-based Isolation
- Uses macOS's packet filter (pfctl)
- Blocks all outbound connections except localhost
- Requires sudo privileges
- **Usage:** `./start_firewalled.sh`

### Testing Network Isolation
```bash
# Run the isolation test
./test_isolation.sh

# Check for outbound connections
lsof -i -P | grep python

# View API session (if using tmux)
tmux attach-session -t llm-api
```

## Configuration

### Environment Variables

**Frontend (configured in docker-compose.yaml):**
```yaml
environment:
  - REACT_APP_API_URL=http://localhost:8000
  - REACT_APP_HF_MODEL_ENDPOINT=http://localhost:8000
```

**API (configured in native_api.py):**
```python
port = int(os.environ.get('PORT', 8000))
```

### Adding Custom Models

1. **Modify the models list** in `api/server.js`:
   ```javascript
   const availableModels = [
     'your-custom-model',
     'another-model',
     // ... existing models
   ];
   ```

2. **Update model parameters** in `api/scripts/generate_response.py` if needed

## Development

### Running in Development Mode

```bash
# Start with automated script (recommended)
./start.sh

# Or manually:
conda activate llm-env
python native_api.py &
docker compose up -d react-frontend

# View API logs
tail -f logs/hf_native_api.log

# Stop services
./stop.sh
```

### Making Changes

1. **Frontend changes**: Edit files in `frontend/src/` - changes will auto-reload
2. **API changes**: Edit files in `native_api.py` - Flask will auto-reload in debug mode
3. **Python scripts**: Edit files in `api/scripts/` - restart the API server

### Debugging

```bash
# View current API logs
tail -f logs/hf_native_api.log

# View timestamped API logs (latest)
ls -la logs/hf_native_api_*.log | tail -1 | awk '{print $9}' | xargs tail -f

# View all timestamped log files
ls -la logs/hf_native_api_*.log

# View frontend logs
docker compose logs react-frontend

# Check API health
curl http://localhost:8000/health

# Check available models
curl http://localhost:8000/models

# Test API directly
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "model": "gpt2"}'
```

## Performance Considerations

- **Metal Acceleration**: Optimized for Apple Silicon with MPS (Metal Performance Shaders)
- **Model Loading**: First request to a model will be slower as it needs to download and load
- **Memory Usage**: GLM-4.5-Air uses ~24-32GB RAM (perfect for 128GB systems)
- **Caching**: Models are cached in memory after first load for faster subsequent requests
- **Quantization**: FP8 versions available for faster inference with minimal quality loss

## Troubleshooting

### Common Issues

1. **Conda environment not activated**:
   ```bash
   conda activate llm-env
   python -c "import torch; print('PyTorch available')"
   ```

2. **Model download fails**:
   - Check internet connection
   - Verify model name is correct
   - Check available disk space

3. **Out of memory errors**:
   - Use smaller models (start with `gpt2` or `distilgpt2`)
   - Close other applications to free RAM
   - Monitor memory usage: `top -l 1 | grep PhysMem`

4. **Port conflicts**:
   - Check if ports are in use: `lsof -i :8000` or `lsof -i :3000`
   - Stop other services using these ports

5. **API server not starting**:
   - Ensure conda environment is activated: `conda activate llm-env`
   - Check Python dependencies: `pip list | grep flask`
   - View error logs: `python native_api.py` (run in foreground)

6. **Frontend can't connect to API**:
   - Check if API is running: `curl http://localhost:8000/health`
   - Verify environment variables: `docker exec huggingface-react-frontend-1 env | grep REACT_APP`
   - Check browser console for connection errors
   - Ensure API URL is set to `http://localhost:8000` (not `host.docker.internal`)

7. **Docker keychain access error** (macOS):
   ```bash
   # Error: "keychain cannot be accessed because the current session does not allow user interaction"
   security -v unlock-keychain ~/Library/Keychains/login.keychain-db
   ```
   - This happens when Docker can't access the macOS keychain
   - Run the command above to unlock the keychain
   - You may need to enter your macOS password
   - After unlocking, try running Docker commands again

8. **Port conflicts**:
   - Check if ports are in use: `lsof -i :8000` or `lsof -i :3000`
   - Kill conflicting processes: `pkill -f "python native_api.py"` or `docker compose down`

### Logs and Debugging

```bash
# View API logs
tail -f logs/hf_native_api.log

# View frontend logs
docker compose logs react-frontend

# Follow logs in real-time
docker compose logs -f react-frontend

# Check system resources
docker stats
```

### Log Management

The API creates timestamped log files for better debugging and monitoring:

- **Current log**: `logs/hf_native_api.log` (always current session)
- **Timestamped logs**: `logs/hf_native_api_YYYYMMDD_HHMMSS.log` (one per session)
- **Auto-cleanup**: Log files older than 7 days are automatically deleted
- **Log format**: `YYYY-MM-DD HH:MM:SS - LEVEL - MESSAGE`

**Example log files:**
```bash
logs/hf_native_api_20250803_105604.log  # Session from Aug 3, 10:56:04
logs/hf_native_api_20250803_110000.log  # Session from Aug 3, 11:00:00
logs/hf_native_api.log                   # Current session
```

## Security Notes

- This setup is for development/local use
- No authentication is implemented
- Models are downloaded from Hugging Face Hub
- Consider implementing rate limiting for production use
- API runs on localhost only (not exposed to network)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with `./start.sh`
5. Submit a pull request

## Files Overview

- `native_api.py` - Main Flask API server with Metal acceleration
- `native_requirements.txt` - Python dependencies for the API
- `start.sh` - Automated startup script
- `stop.sh` - Clean shutdown script
- `frontend/` - React application
- `docker-compose.yaml` - Frontend container configuration
- `logs/` - Application log files (auto-created)

## License

MIT License - see LICENSE file for details 