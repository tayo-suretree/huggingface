import React, { useState, useEffect } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [availableModels, setAvailableModels] = useState([]);
  const [selectedModel, setSelectedModel] = useState('');

  useEffect(() => {
    // Fetch available models when component mounts
    fetchAvailableModels();
  }, []);

  const fetchAvailableModels = async () => {
    try {
      const response = await axios.get(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/models`);
      setAvailableModels(response.data.models || []);
      if (response.data.models && response.data.models.length > 0) {
        setSelectedModel(response.data.models[0]);
      }
    } catch (error) {
      console.error('Error fetching models:', error);
      setMessages([{
        id: 1,
        text: 'Error: Could not connect to the API. Make sure the backend is running.',
        sender: 'system',
        timestamp: new Date()
      }]);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || !selectedModel) return;

    const userMessage = {
      id: Date.now(),
      text: inputMessage,
      sender: 'user',
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    // Add a loading message to show progress
    const loadingMessage = {
      id: Date.now() + 1,
      text: `Loading model ${selectedModel}... This may take a few minutes on first use.`,
      sender: 'system',
      timestamp: new Date()
    };
    setMessages(prev => [...prev, loadingMessage]);

    try {
      const response = await axios.post(`${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/chat`, {
        message: inputMessage,
        model: selectedModel
      });

      const botMessage = {
        id: Date.now() + 2,
        text: response.data.response,
        sender: 'bot',
        timestamp: new Date()
      };

      // Remove the loading message and add the bot response
      setMessages(prev => prev.filter(msg => msg.id !== loadingMessage.id).concat(botMessage));
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: Date.now() + 2,
        text: `Error: Could not get response from the model. ${error.response?.data?.error || error.message || 'Please try again.'}`,
        sender: 'system',
        timestamp: new Date()
      };
      // Remove the loading message and add the error
      setMessages(prev => prev.filter(msg => msg.id !== loadingMessage.id).concat(errorMessage));
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="App">
      <div className="container">
        <h1>Hugging Face LLM Chat</h1>
        
        <div className="model-selector">
          <label htmlFor="model-select">Select Model: </label>
          <select 
            id="model-select"
            value={selectedModel} 
            onChange={(e) => setSelectedModel(e.target.value)}
            disabled={availableModels.length === 0}
          >
            {availableModels.length === 0 ? (
              <option>Loading models...</option>
            ) : (
              availableModels.map(model => (
                <option key={model} value={model}>{model}</option>
              ))
            )}
          </select>
        </div>

        <div className="chat-container">
          <div className="messages">
            {messages.map(message => (
              <div key={message.id} className={`message ${message.sender}-message`}>
                <div className="message-text">
                  {message.sender === 'bot' ? (
                    <ReactMarkdown 
                      remarkPlugins={[remarkGfm]}
                      components={{
                        code: ({node, inline, className, children, ...props}) => {
                          const match = /language-(\w+)/.exec(className || '');
                          return !inline && match ? (
                            <pre className="code-block">
                              <code className={className} {...props}>
                                {children}
                              </code>
                            </pre>
                          ) : (
                            <code className="inline-code" {...props}>
                              {children}
                            </code>
                          );
                        }
                      }}
                    >
                      {message.text}
                    </ReactMarkdown>
                  ) : (
                    message.text
                  )}
                </div>
                <div className="message-timestamp">
                  {message.timestamp.toLocaleTimeString()}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="message bot-message">
                <div className="message-text">Thinking...</div>
              </div>
            )}
          </div>
        </div>

        <div className="input-container">
          <input
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message here..."
            disabled={isLoading || !selectedModel}
          />
          <button 
            onClick={sendMessage}
            disabled={isLoading || !inputMessage.trim() || !selectedModel}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}

export default App; 