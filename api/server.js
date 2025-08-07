const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const { spawn } = require('child_process');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 8000;

// Middleware
app.use(helmet());
app.use(cors());
app.use(morgan('combined'));
app.use(express.json());

// Store loaded models
const loadedModels = new Map();

// Routes
app.get('/health', (req, res) => {
  res.json({ status: 'OK', timestamp: new Date().toISOString() });
});

app.get('/models', (req, res) => {
  try {
    // This would typically scan for available models
    // For now, we'll return a list of common models
    const availableModels = [
      'gpt2',
      'distilgpt2',
      'microsoft/DialoGPT-medium',
      'microsoft/DialoGPT-small',
      'microsoft/DialoGPT-large',
      'zai-org/GLM-4.5-Air',
      'zai-org/GLM-4.5-Air-FP8',
      'zai-org/GLM-4.5',
      'zai-org/GLM-4.5-FP8',
      'openai/gpt-oss-20b'
    ];
    
    res.json({ 
      models: availableModels,
      loaded: Array.from(loadedModels.keys())
    });
  } catch (error) {
    console.error('Error fetching models:', error);
    res.status(500).json({ error: 'Failed to fetch models' });
  }
});

app.post('/chat', async (req, res) => {
  try {
    const { message, model = 'gpt2' } = req.body;
    
    if (!message) {
      return res.status(400).json({ error: 'Message is required' });
    }

    console.log(`Processing message with model: ${model}`);
    console.log(`Message length: ${message.length} characters`);
    console.log(`Timestamp: ${new Date().toISOString()}`);
    
    // Call Python script to generate response
    const response = await generateResponse(message, model);
    
    res.json({ 
      response,
      model,
      timestamp: new Date().toISOString()
    });
    
  } catch (error) {
    console.error('Error in chat endpoint:', error);
    res.status(500).json({ error: 'Failed to generate response' });
  }
});

app.post('/load-model', async (req, res) => {
  try {
    const { model } = req.body;
    
    if (!model) {
      return res.status(400).json({ error: 'Model name is required' });
    }

    console.log(`Loading model: ${model}`);
    
    // Load the model using Python script
    await loadModel(model);
    
    loadedModels.set(model, true);
    
    res.json({ 
      message: `Model ${model} loaded successfully`,
      model,
      timestamp: new Date().toISOString()
    });
    
  } catch (error) {
    console.error('Error loading model:', error);
    res.status(500).json({ error: 'Failed to load model' });
  }
});

// Helper functions
function generateResponse(message, model) {
  return new Promise((resolve, reject) => {
    const pythonScript = path.join(__dirname, 'scripts', 'generate_response.py');
    
    console.log(`Starting Python process for model: ${model}`);
    console.log(`Python script path: ${pythonScript}`);
    
    const pythonProcess = spawn('python3', [
      pythonScript,
      '--message', message,
      '--model', model
    ]);

    let output = '';
    let errorOutput = '';

    pythonProcess.stdout.on('data', (data) => {
      const dataStr = data.toString();
      output += dataStr;
      console.log(`Python stdout: ${dataStr.trim()}`);
    });

    pythonProcess.stderr.on('data', (data) => {
      const dataStr = data.toString();
      errorOutput += dataStr;
      console.log(`Python stderr: ${dataStr.trim()}`);
    });

    pythonProcess.on('close', (code) => {
      console.log(`Python process exited with code: ${code}`);
      if (code !== 0) {
        console.error('Python script error:', errorOutput);
        reject(new Error(`Python script failed with code ${code}`));
      } else {
        try {
          const result = JSON.parse(output.trim());
          console.log(`Successfully parsed response from Python script`);
          resolve(result.response);
        } catch (error) {
          console.error('Failed to parse Python script output:', error);
          console.error('Raw output:', output);
          reject(new Error('Failed to parse Python script output'));
        }
      }
    });

    pythonProcess.on('error', (error) => {
      console.error('Python process error:', error);
      reject(error);
    });
  });
}

function loadModel(model) {
  return new Promise((resolve, reject) => {
    const pythonScript = path.join(__dirname, 'scripts', 'load_model.py');
    
    const pythonProcess = spawn('python3', [
      pythonScript,
      '--model', model
    ]);

    let output = '';
    let errorOutput = '';

    pythonProcess.stdout.on('data', (data) => {
      output += data.toString();
    });

    pythonProcess.stderr.on('data', (data) => {
      errorOutput += data.toString();
    });

    pythonProcess.on('close', (code) => {
      if (code !== 0) {
        console.error('Python script error:', errorOutput);
        reject(new Error(`Python script failed with code ${code}`));
      } else {
        resolve(output.trim());
      }
    });

    pythonProcess.on('error', (error) => {
      reject(error);
    });
  });
}

// Start server
app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`Health check: http://localhost:${PORT}/health`);
  console.log(`Models endpoint: http://localhost:${PORT}/models`);
}); 