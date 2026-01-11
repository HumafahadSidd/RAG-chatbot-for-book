import api from './api';

class ChatService {
  constructor() {
    this.sessions = new Map(); // Cache for session data
  }

  async initializeSession(sessionId = null) {
    let currentSessionId = sessionId;

    // If no session ID provided, create a new session
    if (!currentSessionId) {
      const sessionData = await api.createSession();
      currentSessionId = sessionData.session_id;
    }

    // Get current mode for the session
    let currentMode = 'RAG_MODE'; // Default mode
    try {
      const modeData = await api.getCurrentMode(currentSessionId);
      currentMode = modeData.current_mode;
    } catch (error) {
      console.warn('Could not get current mode, using default:', error);
    }

    // Initialize session in cache
    this.sessions.set(currentSessionId, {
      id: currentSessionId,
      mode: currentMode,
      messages: [],
    });

    return {
      sessionId: currentSessionId,
      mode: currentMode,
    };
  }

  async sendMessage(sessionId, question, mode, selectedText = null) {
    try {
      const response = await api.sendMessage(question, mode, selectedText, sessionId);

      // Update session cache with new messages
      const session = this.sessions.get(sessionId);
      if (session) {
        session.messages.push(
          {
            sender: 'user',
            text: question,
            timestamp: new Date().toISOString(),
            ...(selectedText && { selectedText }) // Include selected text if in selected-text-only mode
          },
          { sender: 'bot', text: response.answer, timestamp: new Date().toISOString() }
        );
      }

      return response;
    } catch (error) {
      console.error('Error sending message:', error);
      throw error;
    }
  }

  async switchMode(sessionId, newMode) {
    try {
      const response = await api.switchMode(newMode, sessionId);
      
      // Update session cache with new mode
      const session = this.sessions.get(sessionId);
      if (session) {
        session.mode = newMode;
      }
      
      return response;
    } catch (error) {
      console.error('Error switching mode:', error);
      throw error;
    }
  }

  async getCurrentMode(sessionId) {
    try {
      const response = await api.getCurrentMode(sessionId);
      return response.current_mode;
    } catch (error) {
      console.error('Error getting current mode:', error);
      throw error;
    }
  }

  getSessionMessages(sessionId) {
    const session = this.sessions.get(sessionId);
    return session ? session.messages : [];
  }

  getSessionMode(sessionId) {
    const session = this.sessions.get(sessionId);
    return session ? session.mode : 'RAG_MODE';
  }
}

export default new ChatService();