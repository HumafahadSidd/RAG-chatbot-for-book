# Implementation Plan: Integrated RAG Chatbot for Book

**Branch**: `1-rag-chatbot-book` | **Date**: 2026-01-09 | **Spec**: [link]
**Input**: Feature specification from `/specs/1-rag-chatbot-book/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a RAG chatbot for a Docusaurus book website with dual-mode operation: RAG mode (retrieving from Qdrant vector database) and selected-text-only mode (using only user-provided text). The system will strictly adhere to the provided context without hallucination or use of general knowledge.

## Technical Context

**Language/Version**: Python 3.11, JavaScript/TypeScript for frontend
**Primary Dependencies**: FastAPI, OpenAI SDK, Qdrant client, Neon Postgres driver
**Storage**: Neon Serverless Postgres (SQL), Qdrant Cloud (Vector)
**Testing**: pytest, Jest
**Target Platform**: Web application
**Project Type**: Web (frontend + backend)
**Performance Goals**: Responses within 5 seconds, 95% accuracy on context-based queries
**Constraints**: Free tier limitations for Qdrant and Neon, no user authentication required
**Scale/Scope**: Single book website with Q&A functionality

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The system must:
- Act only as a book content assistant
- Support two modes: RAG mode and selected-text-only mode
- Never use general knowledge
- Never hallucinate
- Never infer beyond the provided text
- If the answer is not found in the provided context, respond exactly with: "The answer is not available in the provided text."

## High-Level Architecture

The system consists of several key components:

1. **Frontend (Docusaurus Integration)**: React-based chat interface embedded in the Docusaurus book website
2. **Backend API (FastAPI)**: Handles requests, manages mode switching, and orchestrates the response generation
3. **LLM Service (OpenAI)**: Processes queries and generates responses based on provided context
4. **Vector Database (Qdrant)**: Stores and retrieves document embeddings for RAG mode
5. **SQL Database (Neon Postgres)**: Stores metadata, sessions, and query/response logs
6. **Ingestion Pipeline**: Processes book content and stores embeddings in Qdrant

## Component Breakdown

### Frontend Components
- **ChatInterface**: Main UI component for user interactions
- **ModeSelector**: Allows switching between RAG mode and selected-text-only mode
- **TextSelector**: Enables users to select text in the book content
- **MessageHistory**: Displays conversation history

### Backend Components
- **API Router**: Handles HTTP requests and responses
- **ModeManager**: Manages the active mode and ensures proper context usage
- **QueryProcessor**: Orchestrates the query processing pipeline
- **ResponseGenerator**: Formats and validates responses according to constitution
- **SessionManager**: Tracks conversation state

### Ingestion Components
- **DocumentLoader**: Loads book content from source
- **TextSplitter**: Splits content into manageable chunks
- **Embedder**: Generates embeddings for document chunks
- **VectorStore**: Stores embeddings in Qdrant

### Retrieval Components
- **VectorRetriever**: Retrieves relevant chunks from Qdrant based on query
- **ContextBuilder**: Prepares context for LLM based on active mode

### LLM Components
- **PromptBuilder**: Constructs prompts with proper instructions based on mode
- **LLMClient**: Interfaces with OpenAI API
- **ResponseValidator**: Ensures responses comply with constitution rules

### Storage Components
- **PostgresModels**: SQLAlchemy models for metadata storage
- **SessionStore**: Manages session persistence
- **QueryLog**: Logs queries and responses for analytics

## Data Flow Diagrams

### RAG Mode Query Flow
1. User submits query in RAG mode
2. QueryProcessor sends query to VectorRetriever
3. VectorRetriever fetches relevant chunks from Qdrant
4. ContextBuilder prepares context from retrieved chunks
5. PromptBuilder constructs prompt with context and constitution rules
6. LLMClient sends request to OpenAI
7. ResponseValidator ensures compliance with constitution
8. Response returned to user

### Selected-Text-Only Mode Query Flow
1. User submits query with selected text in selected-text-only mode
2. ContextBuilder prepares context from selected text only
3. PromptBuilder constructs prompt with selected text and constitution rules
4. LLMClient sends request to OpenAI
5. ResponseValidator ensures compliance with constitution
6. Response returned to user

### Ingestion Pipeline Flow
1. DocumentLoader loads book content
2. TextSplitter divides content into chunks
3. Embedder generates embeddings for each chunk
4. VectorStore stores embeddings in Qdrant
5. Metadata stored in Neon Postgres

## Folder and Module Structure

### Backend Structure
```
backend/
├── src/
│   ├── models/                 # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── query.py            # Query model
│   │   ├── response.py         # Response model
│   │   ├── document_chunk.py   # Document chunk model
│   │   └── session.py          # Session model
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   ├── mode_manager.py     # Mode switching logic
│   │   ├── query_processor.py  # Query processing orchestration
│   │   ├── response_generator.py # Response generation logic
│   │   ├── vector_retriever.py # Vector database operations
│   │   ├── llm_client.py       # OpenAI API integration
│   │   └── session_manager.py  # Session management
│   ├── api/                    # API endpoints
│   │   ├── __init__.py
│   │   ├── chat.py             # Chat endpoints
│   │   ├── mode.py             # Mode switching endpoints
│   │   └── session.py          # Session endpoints
│   ├── config/                 # Configuration
│   │   ├── __init__.py
│   │   ├── settings.py         # App settings
│   │   └── database.py         # Database configuration
│   ├── utils/                  # Utility functions
│   │   ├── __init__.py
│   │   ├── validators.py       # Input/output validators
│   │   └── constants.py        # Constants and enums
│   └── main.py                 # Application entry point
└── tests/
    ├── unit/
    ├── integration/
    └── conftest.py
```

### Frontend Structure
```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatInterface.jsx
│   │   ├── ModeSelector.jsx
│   │   ├── TextSelector.jsx
│   │   └── MessageHistory.jsx
│   ├── pages/
│   │   └── ChatPage.jsx
│   ├── services/
│   │   ├── api.js              # API client
│   │   └── chatService.js      # Chat-specific logic
│   ├── hooks/
│   │   └── useChat.js          # Chat state management
│   └── styles/
│       └── chat.css
└── tests/
    ├── unit/
    └── integration/
```

## API Endpoint Definitions

### Chat Endpoints
- `POST /api/chat`: Process user query and return response
- `GET /api/chat/history/{session_id}`: Retrieve conversation history

### Mode Endpoints
- `POST /api/mode/switch`: Switch between RAG and selected-text-only modes
- `GET /api/mode/current/{session_id}`: Get current mode

### Session Endpoints
- `POST /api/session/new`: Create new session
- `GET /api/session/{session_id}`: Get session details

## Database Schema Design (Neon)

### Queries Table
- id: UUID (PK)
- session_id: UUID (FK)
- question: TEXT
- mode: VARCHAR(50) (RAG_MODE, SELECTED_TEXT_ONLY_MODE)
- selected_text: TEXT (nullable)
- created_at: TIMESTAMP

### Responses Table
- id: UUID (PK)
- query_id: UUID (FK)
- answer: TEXT
- context_used: JSONB
- created_at: TIMESTAMP

### Sessions Table
- id: UUID (PK)
- created_at: TIMESTAMP
- last_activity: TIMESTAMP

## Vector Schema Design (Qdrant)

### Collection: document_chunks
- Payload:
  - id: UUID
  - document_id: UUID
  - content: TEXT
  - metadata: JSON (source, page_number, etc.)

- Vector Size: 1536 (for OpenAI embeddings)
- Distance Function: Cosine

## Ingestion Pipeline Steps

1. **Document Loading**: Load book content from source (PDF, text, etc.)
2. **Text Splitting**: Divide content into chunks of appropriate size (e.g., 512 tokens)
3. **Embedding Generation**: Create embeddings for each chunk using OpenAI API
4. **Vector Storage**: Store embeddings in Qdrant with associated metadata
5. **Metadata Storage**: Store document metadata in Neon Postgres

## RAG Query Pipeline Steps

1. **Receive Query**: Get user question and session info
2. **Validate Mode**: Ensure RAG mode is active
3. **Retrieve Context**: Query Qdrant for relevant document chunks
4. **Build Prompt**: Construct prompt with retrieved context and constitution rules
5. **Generate Response**: Call OpenAI API with constructed prompt
6. **Validate Response**: Ensure response complies with constitution
7. **Return Result**: Send response back to frontend

## Selected-Text-Only Pipeline Steps

1. **Receive Query**: Get user question and selected text
2. **Validate Mode**: Ensure selected-text-only mode is active
3. **Build Prompt**: Construct prompt with selected text and constitution rules
4. **Generate Response**: Call OpenAI API with constructed prompt
5. **Validate Response**: Ensure response complies with constitution
6. **Return Result**: Send response back to frontend

## Prompting / Constitution Integration Strategy

1. **System Message**: Include constitution rules in system message
2. **Context Injection**: Inject appropriate context based on mode
3. **Response Validation**: Validate responses against constitution rules
4. **Refusal Handling**: Ensure "The answer is not available in the provided text" is returned when appropriate

## Deployment Plan

### Backend Deployment
- Host on Railway or similar platform
- Connect to Neon Postgres and Qdrant Cloud
- Use environment variables for secrets

### Frontend Integration
- Integrate React chat component into Docusaurus site
- Deploy as part of book website
- Use API endpoints to communicate with backend

### CI/CD Pipeline
- Automated testing on pull requests
- Staging deployment for validation
- Production deployment on merge to main

## Security and Secrets Management

### Secrets
- Store API keys in environment variables
- Use Railway's secret management
- Never commit secrets to version control

### Security Measures
- Input validation to prevent prompt injection
- Rate limiting to prevent abuse
- Sanitize user inputs before processing

## Milestones and Phases

### Phase 1: Core Infrastructure
- Set up backend with FastAPI
- Implement basic API endpoints
- Connect to Neon Postgres and Qdrant
- Create basic data models

### Phase 2: RAG Functionality
- Implement document ingestion pipeline
- Create RAG query processing
- Integrate with OpenAI API
- Add response validation

### Phase 3: Dual-Mode Support
- Implement selected-text-only mode
- Add mode switching functionality
- Ensure constitution compliance in both modes

### Phase 4: Frontend Integration
- Create React chat component
- Integrate with Docusaurus site
- Implement UI for mode switching

### Phase 5: Testing and Deployment
- Comprehensive testing
- Performance optimization
- Deploy to production

## Risks and Mitigations

### Risk: Vector Database Costs
- **Mitigation**: Monitor usage closely, implement caching for common queries

### Risk: LLM API Costs
- **Mitigation**: Implement rate limiting, cache responses for common queries

### Risk: Constitution Compliance
- **Mitigation**: Thorough testing of response validation, monitoring for hallucinations

### Risk: Performance Issues
- **Mitigation**: Optimize vector searches, implement async processing, add caching