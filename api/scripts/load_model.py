#!/usr/bin/env python3
"""
Script to preload Hugging Face models
"""

import argparse
import json
import sys
import os
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch

def load_model(model_name):
    """Load a model and tokenizer"""
    try:
        print(f"Loading model: {model_name}", file=sys.stderr)
        
        # Load tokenizer and model
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name)
        
        # Add padding token if it doesn't exist
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        
        # Create pipeline
        generator = pipeline(
            'text-generation',
            model=model,
            tokenizer=tokenizer,
            device=0 if torch.cuda.is_available() else -1
        )
        
        print(f"Model {model_name} loaded successfully", file=sys.stderr)
        return True
        
    except Exception as e:
        print(f"Error loading model {model_name}: {str(e)}", file=sys.stderr)
        raise

def main():
    parser = argparse.ArgumentParser(description='Load Hugging Face model')
    parser.add_argument('--model', required=True, help='Model name')
    
    args = parser.parse_args()
    
    try:
        success = load_model(args.model)
        
        if success:
            result = {
                'status': 'success',
                'message': f'Model {args.model} loaded successfully',
                'model': args.model
            }
            print(json.dumps(result))
        else:
            result = {
                'status': 'error',
                'message': f'Failed to load model {args.model}',
                'model': args.model
            }
            print(json.dumps(result))
            sys.exit(1)
        
    except Exception as e:
        error_result = {
            'status': 'error',
            'message': str(e),
            'model': args.model
        }
        print(json.dumps(error_result))
        sys.exit(1)

if __name__ == '__main__':
    main() 