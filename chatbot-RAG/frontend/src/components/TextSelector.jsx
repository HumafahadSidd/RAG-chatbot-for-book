import React, { useState, useEffect } from 'react';

const TextSelector = ({ onTextSelected }) => {
  const [selectedText, setSelectedText] = useState('');

  useEffect(() => {
    const handleSelection = () => {
      const text = window.getSelection().toString().trim();
      setSelectedText(text);
      if (onTextSelected) {
        onTextSelected(text);
      }
    };

    document.addEventListener('mouseup', handleSelection);
    document.addEventListener('keyup', handleSelection);

    return () => {
      document.removeEventListener('mouseup', handleSelection);
      document.removeEventListener('keyup', handleSelection);
    };
  }, [onTextSelected]);

  return (
    <div className="text-selection-indicator" style={{ display: selectedText ? 'block' : 'none' }}>
      Selected: "{selectedText.substring(0, 50)}{selectedText.length > 50 ? '...' : ''}"
    </div>
  );
};

export default TextSelector;