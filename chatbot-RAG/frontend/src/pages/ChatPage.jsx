import React from 'react';
import ChatInterface from '../components/ChatInterface';
import '../styles/chat.css';

const ChatPage = () => {
  return (
    <div className="chat-page">
      <header className="chat-header">
        <h1>RAG Chatbot for Book</h1>
        <p>Ask questions about the book content in RAG mode or about selected text in selected-text-only mode</p>
      </header>
      
      <main className="chat-main">
        <ChatInterface />
      </main>
      
      <footer className="chat-footer">
        <p>RAG Chatbot &copy; {new Date().getFullYear()} - Powered by OpenAI, Qdrant, and Neon Postgres</p>
      </footer>
    </div>
  );
};

export default ChatPage;