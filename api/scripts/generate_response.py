#!/usr/bin/env python3
"""
Script to generate responses using Hugging Face models
"""

import argparse
import json
import sys
import os
import logging
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
import gc

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr),
        logging.FileHandler('/tmp/hf_model.log')
    ]
)
logger = logging.getLogger(__name__)

# Global model cache
model_cache = {}

def load_model(model_name):
    """Load a model and tokenizer, caching them for reuse"""
    if model_name in model_cache:
        logger.info(f"Model {model_name} already loaded in cache, reusing")
        return model_cache[model_name]
    
    try:
        logger.info(f"Starting to load model: {model_name}")
        logger.info(f"PyTorch version: {torch.__version__}")
        logger.info(f"CUDA available: {torch.cuda.is_available()}")
        logger.info(f"MPS available: {torch.backends.mps.is_available()}")
        logger.info(f"MPS built: {torch.backends.mps.is_built()}")
        
        # Determine the best device to use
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
        
        # Load tokenizer
        logger.info(f"Loading tokenizer for {model_name}...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        logger.info(f"Tokenizer loaded successfully for {model_name}")
        
        # Load model
        logger.info(f"Loading model for {model_name}...")
        if "FP8" in model_name:
            logger.info(f"Loading FP8 quantized model: {model_name}")
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float16,
                device_map="auto" if device != "cpu" else None
            )
        else:
            logger.info(f"Loading standard model: {model_name}")
            model = AutoModelForCausalLM.from_pretrained(model_name)
        
        # Move model to the appropriate device
        if device != "cpu" and not "FP8" in model_name:
            logger.info(f"Moving model to device: {device}")
            model = model.to(device)
        
        # Add padding token if it doesn't exist
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            logger.info(f"Set pad_token to eos_token for {model_name}")
        
        # Create pipeline
        logger.info(f"Creating pipeline for {model_name}...")
        generator = pipeline(
            'text-generation',
            model=model,
            tokenizer=tokenizer,
            device=device,
            torch_dtype=torch.float16 if device != "cpu" else torch.float32
        )
        
        # Cache the pipeline
        model_cache[model_name] = generator
        
        logger.info(f"Model {model_name} loaded successfully and cached")
        return generator
        
    except Exception as e:
        logger.error(f"Error loading model {model_name}: {str(e)}")
        raise

def generate_response(message, model_name, max_length=100):
    """Generate a response using the specified model"""
    try:
        logger.info(f"Generating response for message: '{message[:50]}...' with model: {model_name}")
        generator = load_model(model_name)
        
        # Generate response
        logger.info(f"Starting text generation...")
        response = generator(
            message,
            max_length=max_length,
            num_return_sequences=1,
            temperature=0.7,
            do_sample=True,
            pad_token_id=generator.tokenizer.eos_token_id,
            repetition_penalty=1.1
        )
        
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
        raise

def main():
    parser = argparse.ArgumentParser(description='Generate response using Hugging Face model')
    parser.add_argument('--message', required=True, help='Input message')
    parser.add_argument('--model', default='gpt2', help='Model name')
    parser.add_argument('--max_length', type=int, default=100, help='Maximum response length')
    
    args = parser.parse_args()
    
    logger.info(f"Starting generation with model: {args.model}, max_length: {args.max_length}")
    
    try:
        response = generate_response(args.message, args.model, args.max_length)
        
        # Output JSON result
        result = {
            'response': response,
            'model': args.model,
            'input_message': args.message
        }
        
        print(json.dumps(result))
        
    except Exception as e:
        error_result = {
            'error': str(e),
            'model': args.model,
            'input_message': args.message
        }
        print(json.dumps(error_result))
        sys.exit(1)

if __name__ == '__main__':
    main() 