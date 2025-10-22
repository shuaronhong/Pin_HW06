import React from 'react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import './CodeDisplay.css';

const CodeDisplay = ({ code, onExecute, executing }) => {
  if (!code) return null;

  return (
    <div className="code-display">
      <div className="code-header">
        <h2>🐍 Generated Python Code</h2>
        <p>Here's the Python code to answer your question:</p>
      </div>
      
      <div className="code-content">
        <div className="code-block">
          <div className="code-toolbar">
            <span className="code-language">Python</span>
            <button 
              onClick={onExecute}
              disabled={executing}
              className="execute-btn"
            >
              {executing ? '⏳ Executing...' : '▶️ Run Code'}
            </button>
          </div>
          
          <div className="syntax-highlighter-wrapper">
            <SyntaxHighlighter
              language="python"
              style={tomorrow}
              customStyle={{
                margin: 0,
                borderRadius: '0 0 8px 8px',
                fontSize: '0.9rem',
                lineHeight: '1.5'
              }}
              showLineNumbers={true}
              wrapLines={true}
            >
              {code}
            </SyntaxHighlighter>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CodeDisplay;
