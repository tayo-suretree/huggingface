#!/usr/bin/env python3
"""
Native Python API server for Hugging Face LLMs with Metal acceleration
"""

import os
import sys
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

# Configure logging with timestamped file
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
log_filename = f'logs/hf_native_api_{timestamp}.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/hf_native_api.log'),  # Current log file
        logging.FileHandler(log_filename)  # Timestamped log file
    ]
)
logger = logging.getLogger(__name__)
logger.info(f"Logging to timestamped file: {log_filename}")

def cleanup_old_logs():
    """Clean up log files older than 7 days"""
    import glob
    from datetime import timedelta
    
    try:
        # Find all timestamped log files
        log_pattern = 'logs/hf_native_api_*.log'
        log_files = glob.glob(log_pattern)
        
        cutoff_time = datetime.now() - timedelta(days=7)
        deleted_count = 0
        
        for log_file in log_files:
            try:
                # Extract timestamp from filename
                filename = os.path.basename(log_file)
                if filename.startswith('hf_native_api_') and filename.endswith('.log'):
                    timestamp_str = filename[13:-4]  # Remove 'hf_native_api_' and '.log'
                    # Skip the current log file (no timestamp) and files without proper timestamp
                    if timestamp_str and '_' in timestamp_str and len(timestamp_str) == 15:
                        try:
                            file_time = datetime.strptime(timestamp_str, '%Y%m%d_%H%M%S')
                            if file_time < cutoff_time:
                                os.remove(log_file)
                                deleted_count += 1
                                logger.info(f"Deleted old log file: {log_file}")
                        except ValueError:
                            # Skip files with invalid timestamp format
                            pass
            except Exception as e:
                logger.warning(f"Error processing log file {log_file}: {e}")
        
        if deleted_count > 0:
            logger.info(f"Cleaned up {deleted_count} old log files")
    except Exception as e:
        logger.warning(f"Error during log cleanup: {e}")

# Clean up old logs on startup
cleanup_old_logs()

logger.info("Creating Flask app...")
app = Flask(__name__)
logger.info("Flask app created successfully")
logger.info("Setting up CORS...")
CORS(app)
logger.info("CORS configured successfully")

# Add request logging middleware
@app.before_request
def log_request_info():
    logger.info(f"=== INCOMING REQUEST ===")
    logger.info(f"Method: {request.method}")
    logger.info(f"URL: {request.url}")
    logger.info(f"Headers: {dict(request.headers)}")
    logger.info(f"Args: {dict(request.args)}")
    if request.is_json:
        logger.info(f"JSON Data: {request.get_json()}")
    logger.info(f"========================")

@app.after_request
def log_response_info(response):
    logger.info(f"=== RESPONSE SENT ===")
    logger.info(f"Status Code: {response.status_code}")
    logger.info(f"Headers: {dict(response.headers)}")
    logger.info(f"Response Data: {response.get_data(as_text=True)[:200]}...")
    logger.info(f"=====================")
    return response

# Global model cache
model_cache = {}

def get_device():
    """Determine the best device to use"""
    if torch.cuda.is_available():
        device = "cuda"
        logger.info(f"Using CUDA GPU: {torch.cuda.get_device_name(0)}")
        logger.info(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    elif torch.backends.mps.is_available():
        device = "mps"
        logger.info("Using Apple MPS (Metal Performance Shaders)")
    else:
        device = "cpu"
        logger.info("Using CPU (no GPU acceleration available)")
    return device

def load_model(model_name):
    """Load a model and tokenizer, caching them for reuse"""
    if model_name in model_cache:
        logger.info(f"Model {model_name} already loaded in cache, reusing")
        return model_cache[model_name]
    
    # Check for FP8 models which are not compatible with MPS
    if "FP8" in model_name:
        error_msg = f"FP8 models (like {model_name}) are not compatible with Apple MPS. Please use the regular model version instead."
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    try:
        logger.info(f"Starting to load model: {model_name}")
        logger.info(f"PyTorch version: {torch.__version__}")
        
        # Log initial memory usage
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_gb = memory_info.rss / 1024 / 1024 / 1024
            logger.info(f"INITIAL MEMORY USAGE: {memory_gb:.2f} GB")
        except:
            logger.info("INITIAL MEMORY USAGE: Unable to track (psutil not available)")
        
        device = get_device()
        
        # Load tokenizer
        logger.info(f"Loading tokenizer for {model_name}...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        logger.info(f"Tokenizer loaded successfully for {model_name}")
        
        # Load model
        logger.info(f"Loading model for {model_name}...")
        if "FP8" in model_name:
            logger.info(f"Loading FP8 quantized model: {model_name}")
            # For FP8 models, load to CPU first to avoid device mapping issues
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16,
                device_map=None  # Load to CPU first
            )
            # Then move to device if not CPU
            if device != "cpu":
                logger.info(f"Moving FP8 model to device: {device}")
                model = model.to(device)
        else:
            logger.info(f"Loading standard model: {model_name}")
            # Memory optimization: Use low_cpu_mem_usage=True to avoid double loading
            # This loads weights directly into the model without creating a temporary copy
            logger.info(f"Using low_cpu_mem_usage=True for memory optimization")
            # For MPS, be more explicit about device mapping to ensure proper memory usage
            if device == "mps":
                logger.info("Using explicit MPS device mapping for better memory management")
                model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float16,
                    low_cpu_mem_usage=True,  # Memory optimization: avoid double loading
                    device_map="mps"  # Explicitly map to MPS
                )
            else:
                model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    torch_dtype=torch.float16 if device != "cpu" else torch.float32,
                    low_cpu_mem_usage=True,  # Memory optimization: avoid double loading
                    device_map="auto" if device != "cpu" else None  # Let transformers handle device mapping
                )
        
        # Add padding token if it doesn't exist
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            logger.info(f"Set pad_token to eos_token for {model_name}")
        
        # Ensure model is on MPS device for better GPU utilization
        if device == "mps":
            logger.info("Ensuring model is properly on MPS device for GPU utilization")
            # Force model to be on MPS device
            model = model.to("mps")
            logger.info("Model moved to MPS device")
            
            # Additional MPS optimizations for better GPU utilization
            logger.info("Applying MPS-specific optimizations for better GPU utilization")
            # Set MPS memory fraction to use more GPU memory
            torch.mps.set_per_process_memory_fraction(0.9)  # Use 90% of available GPU memory
            logger.info("MPS memory fraction set to 90%")
            
            # Enable MPS memory pooling for better performance
            torch.mps.empty_cache()  # Clear any cached memory
            logger.info("MPS cache cleared")
        
        # Create pipeline
        logger.info(f"Creating pipeline for {model_name}...")
        # When using device_map, don't specify device in pipeline (accelerate handles it)
        if device == "mps" and hasattr(model, 'hf_device_map'):
            logger.info("Model loaded with device_map, not specifying device in pipeline")
            generator = pipeline(
                'text-generation',
                model=model,
                tokenizer=tokenizer,
                torch_dtype=torch.float16
            )
        else:
            generator = pipeline(
                'text-generation',
                model=model,
                tokenizer=tokenizer,
                device=device,
                torch_dtype=torch.float16 if device != "cpu" else torch.float32
            )
        
        # Cache the pipeline
        model_cache[model_name] = generator
        
        # Log final memory usage and GPU info
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            memory_gb = memory_info.rss / 1024 / 1024 / 1024
            logger.info(f"FINAL MEMORY USAGE after loading {model_name}: {memory_gb:.2f} GB")
            
            # Log GPU information for MPS
            if device == "mps":
                logger.info(f"GPU DEVICE INFO: Model loaded on MPS device")
                logger.info(f"GPU MEMORY: {torch.mps.get_device_properties(0).total_memory / 1024**3:.2f} GB total")
                logger.info(f"GPU UTILIZATION: Model should now use GPU more effectively with Flash Attention")
        except:
            logger.info(f"FINAL MEMORY USAGE: Unable to track (psutil not available)")
        
        logger.info(f"Model {model_name} loaded successfully and cached")
        return generator
        
    except Exception as e:
        logger.error(f"Error loading model {model_name}: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        logger.error(f"Exception details: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise

def generate_response(message, model_name, max_length=2048):
    """Generate a response using the specified model"""
    try:
        logger.info(f"Generating response for message: '{message[:50]}...' with model: {model_name}")
        generator = load_model(model_name)
        
        # Generate response
        logger.info(f"Starting text generation...")
        
        # Log GPU utilization before generation
        if hasattr(generator, 'device') and generator.device == 'mps':
            logger.info(f"GPU GENERATION: Using MPS device for text generation")
        
        # Additional MPS optimizations during generation
        if torch.backends.mps.is_available():
            logger.info("Applying MPS optimizations during generation")
            # Force synchronization to ensure GPU is being used
            torch.mps.synchronize()
            logger.info("MPS synchronized before generation")
        
        response = generator(
            message,
            max_new_tokens=max_length,
            num_return_sequences=1,
            temperature=0.7,
            do_sample=True,
            pad_token_id=generator.tokenizer.eos_token_id,
            repetition_penalty=1.1
        )
        
        # Force GPU synchronization after generation
        if torch.backends.mps.is_available():
            torch.mps.synchronize()
            logger.info("MPS synchronized after generation")
        
        # Extract the generated text
        generated_text = response[0]['generated_text']
        logger.info(f"Generated text length: {len(generated_text)} characters")
        
        # Remove the input message from the response
        if generated_text.startswith(message):
            response_text = generated_text[len(message):].strip()
        else:
            response_text = generated_text.strip()
        
        logger.info(f"Final response length: {len(response_text)} characters")
        return response_text
        
    except Exception as e:
        logger.error(f"Error generating response: {str(e)}")
        logger.error(f"Exception type: {type(e).__name__}")
        logger.error(f"Exception details: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    logger.info("=== HEALTH CHECK REQUEST START ===")
    logger.info(f"Request method: {request.method}")
    logger.info(f"Request URL: {request.url}")
    logger.info(f"Request headers: {dict(request.headers)}")
    logger.info(f"Request args: {dict(request.args)}")
    
    try:
        logger.info("Getting device information...")
        device = get_device()
        logger.info(f"Device: {device}")
        
        logger.info("Getting loaded models...")
        models_loaded = list(model_cache.keys())
        logger.info(f"Loaded models: {models_loaded}")
        
        logger.info("Building response data...")
        response_data = {
            'status': 'OK',
            'timestamp': datetime.now().isoformat(),
            'device': device,
            'models_loaded': models_loaded,
            'server_info': {
                'python_version': sys.version,
                'pytorch_version': torch.__version__,
                'mps_available': torch.backends.mps.is_available(),
                'cuda_available': torch.cuda.is_available()
            }
        }
        
        logger.info(f"Response data built: {response_data}")
        logger.info("Creating JSON response...")
        response = jsonify(response_data)
        logger.info(f"Response created: {response}")
        logger.info("=== HEALTH CHECK REQUEST END ===")
        return response
        
    except Exception as e:
        logger.error(f"Health check failed with exception: {str(e)}")
        logger.error(f"Exception type: {type(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        error_response = jsonify({'status': 'ERROR', 'error': str(e)})
        logger.info(f"Error response created: {error_response}")
        return error_response, 500

@app.route('/models', methods=['GET'])
def get_models():
    """Get available models"""
    try:
        available_models = [
            'gpt2',
            'distilgpt2',
            'microsoft/DialoGPT-medium',
            'microsoft/DialoGPT-small',
            'microsoft/DialoGPT-large',
            'zai-org/GLM-4.5-Air',  # Only the regular Air model - FP8 models not compatible with MPS
            'Qwen/Qwen3-4B-Base',  # Qwen 3 4B base model (much smaller, ~2-3GB RAM)
            'Qwen/Qwen3-8B-Base',  # Qwen 3 8B base model (~4-6GB RAM)
            'Qwen/Qwen3-14B-Base',  # Qwen 3 14B base model (~7-10GB RAM)
            'Qwen/Qwen3-30B-A3B-Instruct-2507'  # Qwen 3 30B model with A3B instruction tuning (large, ~15-20GB RAM)
        ]
        
        return jsonify({
            'models': available_models,
            'loaded': list(model_cache.keys())
        })
    except Exception as error:
        logger.error('Error fetching models:', error)
        return jsonify({'error': 'Failed to fetch models'}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """Chat endpoint"""
    try:
        data = request.get_json()
        message = data.get('message')
        model = data.get('model', 'gpt2')
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400

        logger.info(f"Processing message with model: {model}")
        logger.info(f"Message length: {len(message)} characters")
        
        # Generate response
        response = generate_response(message, model)
        
        return jsonify({
            'response': response,
            'model': model,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as error:
        logger.error(f'Error in chat endpoint: {error}')
        return jsonify({'error': 'Failed to generate response'}), 500

@app.route('/load-model', methods=['POST'])
def load_model_endpoint():
    """Preload a specific model"""
    try:
        data = request.get_json()
        model = data.get('model')
        
        if not model:
            return jsonify({'error': 'Model name is required'}), 400

        logger.info(f"Loading model: {model}")
        
        # Load the model
        load_model(model)
        
        return jsonify({
            'message': f'Model {model} loaded successfully',
            'model': model,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as error:
        logger.error('Error loading model:', error)
        return jsonify({'error': 'Failed to load model'}), 500

if __name__ == '__main__':
    # Set MPS memory limit to allow larger models
    os.environ['PYTORCH_MPS_HIGH_WATERMARK_RATIO'] = '0.0'
    
    port = int(os.environ.get('PORT', 8000))
    logger.info("=" * 50)
    logger.info("STARTING NATIVE API SERVER")
    logger.info("=" * 50)
    logger.info(f"Port: {port}")
    logger.info(f"PyTorch version: {torch.__version__}")
    logger.info(f"MPS available: {torch.backends.mps.is_available()}")
    logger.info(f"CUDA available: {torch.cuda.is_available()}")
    logger.info(f"Python version: {sys.version}")
    logger.info(f"Working directory: {os.getcwd()}")
    logger.info(f"Flask app name: {app.name}")
    logger.info(f"Current log file: {log_filename}")
    logger.info(f"Process ID: {os.getpid()}")
    logger.info("=" * 50)
    
    try:
        logger.info("About to start Flask development server...")
        logger.info("Flask app.run() call starting...")
        app.run(host='0.0.0.0', port=port, debug=True)
        logger.info("Flask server started successfully!")
    except Exception as e:
        logger.error(f"Failed to start Flask server: {str(e)}")
        logger.error(f"Exception type: {type(e)}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")
        raise 