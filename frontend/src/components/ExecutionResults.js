import React from 'react';
import './ExecutionResults.css';

const ExecutionResults = ({ result }) => {
  if (!result) return null;

  const isError = result.includes('ERROR:') || result.includes('Error') || result.includes('Exception');

  return (
    <div className={`execution-results ${isError ? 'error' : 'success'}`}>
      <div className="results-header">
        <h2>
          {isError ? '❌ Execution Error' : '✅ Execution Results'}
        </h2>
        <p>
          {isError 
            ? 'The code execution encountered an error:' 
            : 'Here are the results from running the Python code:'
          }
        </p>
      </div>
      
      <div className="results-content">
        <div className="results-block">
          <div className="results-toolbar">
            <span className="results-type">
              {isError ? 'Error Output' : 'Console Output'}
            </span>
            <span className="results-timestamp">
              {new Date().toLocaleTimeString()}
            </span>
          </div>
          
          <div className="results-text">
            <pre>{result}</pre>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExecutionResults;
