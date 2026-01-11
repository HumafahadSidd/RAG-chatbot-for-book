import React, { useState, useEffect, useRef } from 'react';
import { useChat } from '../hooks/useChat';
import './ChatInterface.css';

const ChatInterface = ({ sessionId = null }) => {
  const {
    messages,
    sendMessage,
    currentMode,
    switchMode,
    isLoading,
    error
  } = useChat(sessionId);

  const [inputValue, setInputValue] = useState('');
  const [selectedText, setSelectedText] = useState('');
  const messagesEndRef = useRef(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputValue.trim()) {
      sendMessage(inputValue, selectedText);
      setInputValue('');
    }
  };

  const handleModeSwitch = (newMode) => {
    switchMode(newMode);
  };

  // Handle text selection
  useEffect(() => {
    const handleSelection = () => {
      const text = window.getSelection().toString().trim();
      setSelectedText(text);
    };

    document.addEventListener('mouseup', handleSelection);
    document.addEventListener('keyup', handleSelection);

    return () => {
      document.removeEventListener('mouseup', handleSelection);
      document.removeEventListener('keyup', handleSelection);
    };
  }, []);

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <h2>Book Assistant</h2>
        <div className="mode-selector">
          <button
            className={currentMode === 'RAG_MODE' ? 'active' : ''}
            onClick={() => handleModeSwitch('RAG_MODE')}
          >
            RAG Mode
          </button>
          <button
            className={currentMode === 'SELECTED_TEXT_ONLY_MODE' ? 'active' : ''}
            onClick={() => handleModeSwitch('SELECTED_TEXT_ONLY_MODE')}
          >
            Selected Text Mode
          </button>
          <span className="current-mode">Current: {currentMode.replace('_', ' ')}</span>
        </div>
      </div>

      <div className="chat-messages">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`message ${message.sender}`}
          >
            <div className="message-content">
              {message.text}
            </div>
            <div className="message-timestamp">
              {new Date(message.timestamp).toLocaleTimeString()}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="message bot">
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {error && (
        <div className="error-message">
          Error: {error}
        </div>
      )}

      {currentMode === 'SELECTED_TEXT_ONLY_MODE' && selectedText && (
        <div className="selected-text-preview">
          <strong>Selected Text:</strong> "{selectedText.substring(0, 100)}{selectedText.length > 100 ? '...' : ''}"
        </div>
      )}

      <form className="chat-input-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder={
            currentMode === 'SELECTED_TEXT_ONLY_MODE' && selectedText
              ? "Ask a question about the selected text..."
              : "Ask a question about the book..."
          }
          disabled={isLoading}
        />
        <button type="submit" disabled={isLoading || !inputValue.trim()}>
          Send
        </button>
      </form>
    </div>
  );
};

export default ChatInterface;