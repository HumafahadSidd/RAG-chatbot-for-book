# Quickstart Guide: Integrated RAG Chatbot for Book

**Feature**: 1-rag-chatbot-book
**Date**: 2026-01-09

## Overview
This guide provides instructions to quickly set up and run the RAG Chatbot for Book project.

## Prerequisites
- Python 3.11+
- Node.js 18+
- Access to OpenAI API
- Access to Qdrant Cloud
- Access to Neon Serverless Postgres

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the backend directory:
```env
OPENAI_API_KEY=your_openai_api_key
QDRANT_URL=your_qdrant_cloud_url
QDRANT_API_KEY=your_qdrant_api_key
DATABASE_URL=your_neon_postgres_connection_string
```

### 4. Frontend Setup
```bash
cd frontend
npm install
```

### 5. Run the Application
Backend:
```bash
cd backend
python -m src.main
```

Frontend:
```bash
cd frontend
npm run dev
```

## Usage
1. Navigate to your Docusaurus book website
2. Use the chat interface to ask questions about the book content
3. Toggle between RAG mode and selected-text-only mode as needed
4. Select text in the book and ask questions about only that text

## Testing
Run backend tests:
```bash
cd backend
pytest
```

Run frontend tests:
```bash
cd frontend
npm test
```

## Troubleshooting
- If the chatbot doesn't respond, check that all API keys are correctly set
- If vector search is slow, verify your Qdrant Cloud connection
- If database operations fail, check your Neon Postgres connection