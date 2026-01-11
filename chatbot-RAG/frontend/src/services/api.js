const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || '/api';

class ApiService {
  constructor() {
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const config = {
      headers: { ...this.defaultHeaders, ...options.headers },
      ...options,
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  // Chat API methods
  async sendMessage(question, mode, selectedText, sessionId) {
    return this.request('/chat', {
      method: 'POST',
      body: JSON.stringify({
        question,
        mode,
        selected_text: selectedText,
        session_id: sessionId,
      }),
    });
  }

  async getChatHistory(sessionId) {
    return this.request(`/chat/history/${sessionId}`);
  }

  // Mode API methods
  async switchMode(mode, sessionId) {
    return this.request('/mode/switch', {
      method: 'POST',
      body: JSON.stringify({
        mode,
        session_id: sessionId,
      }),
    });
  }

  async getCurrentMode(sessionId) {
    return this.request(`/mode/current/${sessionId}`);
  }

  // Session API methods
  async createSession() {
    return this.request('/session/new', {
      method: 'POST',
    });
  }

  async getSession(sessionId) {
    return this.request(`/session/${sessionId}`);
  }
}

export default new ApiService();