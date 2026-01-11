# Cohere-based RAG Chatbot for Book

This is a Retrieval-Augmented Generation (RAG) system that integrates with Docusaurus-based book websites. The system uses Cohere embeddings to provide accurate answers based on book content and user-selected text.

## Features

- **Dual Mode Operation**: 
  - RAG mode: Retrieves relevant information from indexed documents
  - Selected-text-only mode: Answers questions based only on user-selected text

- **Cohere Integration**: Uses Cohere's embedding models for semantic search

- **Vector Database**: Qdrant for efficient similarity search

- **Docusaurus Integration**: Seamless integration with existing book websites

## Architecture

- **Backend**: FastAPI application
- **Frontend**: React components for Docusaurus integration
- **Embeddings**: Cohere API
- **Vector Storage**: Qdrant
- **Metadata Storage**: Neon Postgres

## Setup

1. Clone the repository
2. Install backend dependencies: `pip install -r backend/requirements.txt`
3. Install frontend dependencies: `npm install` in the frontend directory
4. Set up environment variables in `backend/.env`
5. Run the backend: `cd backend && python -m src.main`
6. Run the frontend: `cd frontend && npm run dev`

## Environment Variables

Create a `.env` file in the backend directory with the following variables:

- `COHERE_API_KEY`: Your Cohere API key
- `QDRANT_URL`: Your Qdrant instance URL
- `QDRANT_API_KEY`: Your Qdrant API key
- `DATABASE_URL`: Your Neon Postgres connection string
- `SECRET_KEY`: Secret key for JWT tokens

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.