import React from 'react';
import './PlanDisplay.css';

const PlanDisplay = ({ plan }) => {
  if (!plan) return null;

  const renderPlanContent = (content) => {
    if (typeof content === 'string') {
      return <p>{content}</p>;
    }
    
    if (Array.isArray(content)) {
      return (
        <ul>
          {content.map((item, index) => (
            <li key={index}>{renderPlanContent(item)}</li>
          ))}
        </ul>
      );
    }
    
    if (typeof content === 'object') {
      return (
        <div className="plan-object">
          {Object.entries(content).map(([key, value]) => (
            <div key={key} className="plan-field">
              <strong>{key}:</strong>
              <div className="plan-value">{renderPlanContent(value)}</div>
            </div>
          ))}
        </div>
      );
    }
    
    return <span>{String(content)}</span>;
  };

  return (
    <div className="plan-display">
      <div className="plan-header">
        <h2>📋 Generated Plan</h2>
        <p>Here's the plan for answering your question:</p>
      </div>
      <div className="plan-content">
        {renderPlanContent(plan)}
      </div>
    </div>
  );
};

export default PlanDisplay;
