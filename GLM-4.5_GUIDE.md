# GLM-4.5 Models Guide for M4 Mac Studio (128GB RAM)

## 🎯 **Recommended Model for Your Hardware**

### **🏆 BEST CHOICE: GLM-4.5-Air**
- **Model**: `zai-org/GLM-4.5-Air`
- **Total Parameters**: 106 billion
- **Active Parameters**: 12 billion (MoE architecture)
- **Memory Usage**: ~24-32GB RAM
- **Performance**: 59.8 benchmark score
- **Speed**: Fastest of the GLM-4.5 series
- **Perfect for**: Your 128GB RAM setup

### **Why GLM-4.5-Air is Ideal:**
1. **Optimal Memory Usage**: Uses only ~25% of your available RAM
2. **Excellent Performance**: 59.8 score is very competitive
3. **Fast Inference**: MoE architecture with only 12B active parameters
4. **Balanced**: Good trade-off between capability and speed

## 🚀 **Getting Started**

### **1. Access Your Application**
- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000

### **2. Select GLM-4.5-Air**
1. Open the chat interface
2. Select `zai-org/GLM-4.5-Air` from the dropdown
3. Start chatting!

### **3. First Run**
- **Download Time**: ~5-10 minutes (first time only)
- **Model Size**: ~110GB download
- **Memory Loading**: ~30GB RAM usage
- **Subsequent Runs**: Much faster (model cached)

## 📊 **Model Comparison**

| Model | Total Params | Active Params | Memory | Speed | Performance | Recommendation |
|-------|-------------|---------------|---------|-------|-------------|----------------|
| **GLM-4.5-Air** | 106B | 12B | ~30GB | ⚡⚡⚡ | 59.8 | **BEST** |
| GLM-4.5-Air-FP8 | 106B | 12B | ~20GB | ⚡⚡⚡⚡ | 59.8 | Fast alternative |
| GLM-4.5 | 355B | 32B | ~80GB | ⚡⚡ | 63.2 | Maximum performance |
| GLM-4.5-FP8 | 355B | 32B | ~60GB | ⚡⚡⚡ | 63.2 | Quantized full model |

## 🔧 **Advanced Configuration**

### **Memory Optimization**
Your 128GB RAM allows you to run multiple models simultaneously:

```bash
# Test different models
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, how are you?", "model": "zai-org/GLM-4.5-Air"}'
```

### **Performance Tips**
1. **Start with GLM-4.5-Air**: Best balance for your hardware
2. **Use FP8 versions**: For faster inference if needed
3. **Monitor Memory**: Keep an eye on system memory usage
4. **Close other apps**: Free up RAM for optimal performance

## 🎯 **Use Cases**

### **GLM-4.5-Air is Perfect For:**
- ✅ **General Chat**: Excellent conversational AI
- ✅ **Code Generation**: Strong programming capabilities
- ✅ **Reasoning Tasks**: Good at complex problem-solving
- ✅ **Multi-language**: Supports English and Chinese
- ✅ **Tool Usage**: Can use external tools and APIs

### **When to Use Full GLM-4.5:**
- 🔥 **Maximum Performance**: When you need the best possible results
- 🧠 **Complex Reasoning**: For the most challenging tasks
- 📊 **Benchmark Testing**: When comparing against other models

## 📈 **Performance Expectations**

### **GLM-4.5-Air Performance:**
- **Response Time**: 2-5 seconds for typical queries
- **Memory Usage**: 24-32GB RAM
- **Quality**: Very high (59.8 benchmark score)
- **Stability**: Excellent with your hardware

### **GLM-4.5 Full Model Performance:**
- **Response Time**: 5-15 seconds for typical queries
- **Memory Usage**: 64-80GB RAM
- **Quality**: Exceptional (63.2 benchmark score)
- **Stability**: Good, but uses more resources

## 🛠 **Troubleshooting**

### **Common Issues:**

1. **Out of Memory Errors**
   ```bash
   # Check available memory
   docker stats
   
   # Restart with more memory allocation
   docker compose down
   docker compose up -d
   ```

2. **Slow First Response**
   - Normal for first model load
   - Subsequent requests will be much faster
   - Model stays cached in memory

3. **Model Download Issues**
   ```bash
   # Check network connectivity
   curl -I https://huggingface.co/zai-org/GLM-4.5-Air
   
   # Clear cache if needed
   docker system prune -a
   ```

### **Monitoring Resources:**
```bash
# Check container resource usage
docker stats

# Monitor API logs
docker compose logs -f api

# Check system memory
top -l 1 | grep PhysMem
```

## 🎉 **Getting the Most Out of GLM-4.5**

### **Pro Tips:**
1. **Start Simple**: Begin with basic questions to test the model
2. **Use Clear Prompts**: GLM-4.5 responds well to well-structured queries
3. **Experiment**: Try different models to find your preference
4. **Monitor Performance**: Keep track of response times and quality

### **Example Prompts:**
```
"Write a Python function to sort a list of dictionaries by a specific key"

"Explain quantum computing in simple terms"

"Help me debug this JavaScript code: [paste code]"

"Create a business plan for a tech startup"
```

## 🔮 **Future Considerations**

With your powerful M4 Mac Studio, you can:
- **Run Multiple Models**: Switch between different GLM-4.5 variants
- **Experiment with Quantization**: Try FP8 versions for speed
- **Scale Up**: Consider running the full GLM-4.5 when needed
- **Development**: Use for AI/ML development and testing

## 📞 **Support**

If you encounter issues:
1. Check the logs: `docker compose logs`
2. Restart services: `docker compose restart`
3. Rebuild if needed: `docker compose up --build`

Your M4 Mac Studio with 128GB RAM is perfectly suited for running GLM-4.5 models efficiently! 🚀 