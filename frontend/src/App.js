import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';
import PlanDisplay from './components/PlanDisplay';
import CodeDisplay from './components/CodeDisplay';
import ExecutionResults from './components/ExecutionResults';

function App() {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [plan, setPlan] = useState(null);
  const [pythonCode, setPythonCode] = useState('');
  const [executionResult, setExecutionResult] = useState('');
  const [error, setError] = useState('');
  const [executing, setExecuting] = useState(false);
  
  // Speech recognition states
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(false);
  const [recognition, setRecognition] = useState(null);
  const [selectedLanguage, setSelectedLanguage] = useState('en-US');

  // Initialize speech recognition
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      const recognitionInstance = new SpeechRecognition();
      
      recognitionInstance.continuous = false;
      recognitionInstance.interimResults = false;
      recognitionInstance.lang = selectedLanguage;
      
      recognitionInstance.onstart = () => {
        setIsListening(true);
      };
      
      recognitionInstance.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setQuestion(prev => prev + (prev ? ' ' : '') + transcript);
        setIsListening(false);
      };
      
      recognitionInstance.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
      };
      
      recognitionInstance.onend = () => {
        setIsListening(false);
      };
      
      setRecognition(recognitionInstance);
      setSpeechSupported(true);
    }
  }, [selectedLanguage]);

  // Handle speech recognition start/stop
  const handleSpeechToggle = () => {
    if (!recognition) return;
    
    if (isListening) {
      recognition.stop();
    } else {
      recognition.start();
    }
  };

  // Handle language change
  const handleLanguageChange = (e) => {
    setSelectedLanguage(e.target.value);
    if (isListening) {
      recognition.stop();
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;

    setLoading(true);
    setError('');
    setPlan(null);
    setPythonCode('');
    setExecutionResult('');

    try {
      const response = await axios.post('/chat', {
        question: question.trim()
      });

      setPlan(response.data.plan);
      setPythonCode(response.data.python_code);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate code');
    } finally {
      setLoading(false);
    }
  };

  const handleExecuteCode = async () => {
    if (!pythonCode) return;

    setExecuting(true);
    setExecutionResult('');

    try {
      const response = await axios.post('/execute', {
        code: pythonCode
      });

      setExecutionResult(response.data.result);
    } catch (err) {
      setExecutionResult(`Error executing code: ${err.response?.data?.detail || err.message}`);
    } finally {
      setExecuting(false);
    }
  };

  const handleNewQuestion = () => {
    setQuestion('');
    setPlan(null);
    setPythonCode('');
    setExecutionResult('');
    setError('');
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Excel Chatbot</h1>
        <p>Ask questions about your Excel data and get Python code solutions</p>
      </header>

      <main className="App-main">
        <div className="question-section">
          <form onSubmit={handleSubmit} className="question-form">
            <div className="input-group">
              <div className="input-row">
                <textarea
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Ask a question about your Excel data..."
                  className="question-input"
                  rows="3"
                  disabled={loading}
                />
                <div className="speech-controls">
                  {speechSupported && (
                    <select
                      className="language-selector"
                      value={selectedLanguage}
                      onChange={handleLanguageChange}
                      disabled={loading || isListening}
                    >
                      <option value="en-US">🇺🇸 English</option>
                      <option value="zh-CN">🇨🇳 中文</option>
                    </select>
                  )}
                  {speechSupported && (
                    <button
                      type="button"
                      className={`speech-btn ${isListening ? 'listening' : ''}`}
                      onClick={handleSpeechToggle}
                      disabled={loading}
                      title={isListening ? 'Stop recording' : 'Start voice input'}
                    >
                      <span className="mic-icon">🎤</span>
                      {isListening && <span className="pulse"></span>}
                    </button>
                  )}
                </div>
              </div>
              <button 
                type="submit" 
                className="submit-btn"
                disabled={loading || !question.trim()}
              >
                {loading ? 'Generating...' : 'Ask Question'}
              </button>
            </div>
          </form>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}
        </div>

        {plan && (
          <PlanDisplay plan={plan} />
        )}

        {pythonCode && (
          <CodeDisplay 
            code={pythonCode} 
            onExecute={handleExecuteCode}
            executing={executing}
          />
        )}

        {executionResult && (
          <ExecutionResults result={executionResult} />
        )}

        {(plan || pythonCode || executionResult) && (
          <div className="new-question-section">
            <button onClick={handleNewQuestion} className="new-question-btn">
              Ask New Question
            </button>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
