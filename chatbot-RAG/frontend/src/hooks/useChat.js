import { useState, useEffect } from 'react';
import chatService from '../services/chatService';

export const useChat = (initialSessionId = null) => {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [currentMode, setCurrentMode] = useState('RAG_MODE');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // Initialize session on mount
  useEffect(() => {
    const initSession = async () => {
      try {
        setIsLoading(true);
        const sessionData = await chatService.initializeSession(initialSessionId);
        setSessionId(sessionData.sessionId);
        setCurrentMode(sessionData.mode);
        setMessages(chatService.getSessionMessages(sessionData.sessionId));
      } catch (err) {
        setError(err.message);
      } finally {
        setIsLoading(false);
      }
    };

    initSession();
  }, [initialSessionId]);

  // Update messages and mode when session changes
  useEffect(() => {
    if (sessionId) {
      setMessages(chatService.getSessionMessages(sessionId));
      setCurrentMode(chatService.getSessionMode(sessionId));
    }
  }, [sessionId]);

  const sendMessage = async (question, selectedText = null) => {
    if (!sessionId) {
      setError('Session not initialized');
      return;
    }

    try {
      setIsLoading(true);
      setError(null);

      // Add user message optimistically
      const userMessage = {
        sender: 'user',
        text: question,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, userMessage]);

      // Send to backend and get response
      const response = await chatService.sendMessage(
        sessionId,
        question,
        currentMode,
        selectedText
      );

      // Add bot response
      const botMessage = {
        sender: 'bot',
        text: response.answer,
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, botMessage]);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const switchMode = async (newMode) => {
    if (!sessionId) {
      setError('Session not initialized');
      return;
    }

    try {
      setIsLoading(true);
      await chatService.switchMode(sessionId, newMode);
      setCurrentMode(newMode);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return {
    messages,
    sendMessage,
    currentMode,
    switchMode,
    isLoading,
    error,
  };
};