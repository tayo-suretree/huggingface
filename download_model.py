#!/usr/bin/env python3
import os
import sys
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

def download_model(model_name):
    print(f"Downloading model: {model_name}")
    print("This may take several minutes depending on your internet connection...")
    
    try:
        # Download tokenizer
        print("Downloading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        print("✅ Tokenizer downloaded successfully")
        
        # Download model
        print("Downloading model (this is the large part)...")
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True,
            device_map="auto"
        )
        print("✅ Model downloaded successfully")
        
        # Test that it can be loaded
        print("Testing model loading...")
        test_pipeline = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            low_cpu_mem_usage=True,
            device_map="auto"
        )
        print("✅ Model can be loaded successfully")
        
        print(f"🎉 Model {model_name} has been downloaded and cached!")
        return True
        
    except Exception as e:
        print(f"❌ Error downloading model: {e}")
        return False

if __name__ == "__main__":
    model_name = sys.argv[1] if len(sys.argv) > 1 else "openai/gpt-oss-20b"
    success = download_model(model_name)
    sys.exit(0 if success else 1)
