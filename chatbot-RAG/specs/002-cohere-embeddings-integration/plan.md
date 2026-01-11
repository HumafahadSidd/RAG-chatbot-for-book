

# Implementation Plan: Cohere Embeddings Integration

**Branch**: `002-cohere-embeddings-integration` | **Date**: 2026-01-11 | **Spec**: [link]
**Input**: Feature specification from `/specs/002-cohere-embeddings-integration/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

This plan outlines the implementation of a Cohere-based RAG (Retrieval Augmented Generation) system that integrates with an existing chatbot application. The system will allow users to upload documents, generate embeddings using Cohere's embed-english-v2.0 model, store them in a vector database, and perform semantic search. The solution will be deployed with Docker, supporting both local development and cloud deployment on Railway/VPS for the backend and Vercel for the frontend.

## Technical Context

**Language/Version**: Python 3.11, JavaScript/TypeScript for frontend
**Primary Dependencies**: FastAPI, Cohere SDK, Qdrant, LangChain, React
**Storage**: Qdrant vector database, with file storage for documents
**Testing**: pytest for backend, Jest/React Testing Library for frontend
**Target Platform**: Linux server (Docker container), with Vercel and Railway/VPS deployment
**Project Type**: Web application with backend API and frontend UI
**Performance Goals**: <2 seconds response time for search with 10k documents, process 100+ docs in batch
**Constraints**: <50MB file size limit, 95% API success rate, no hallucination in responses
**Scale/Scope**: Support for thousands of documents with semantic search capabilities

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- ✅ Strict Context Adherence: System will only use information from provided documents and retrieved chunks
- ✅ Hallucination Prevention: RAG system will cite sources and refuse to answer when info not in context
- ✅ Mode-Based Operation: Will support both RAG mode and selected-text-only mode
- ✅ Deterministic Response Protocol: Responses will be consistent for identical inputs and contexts
- ✅ Transparent Limitations: System will clearly indicate when answer is not available in provided text

## Project Structure

### Documentation (this feature)

```text
specs/002-cohere-embeddings-integration/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── main.py                 # FastAPI application entry point
│   ├── config/                 # Configuration and settings
│   │   ├── __init__.py
│   │   └── settings.py
│   ├── models/                 # Pydantic models and data schemas
│   │   ├── __init__.py
│   │   ├── document.py
│   │   ├── chunk.py
│   │   └── search.py
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   ├── cohere_service.py
│   │   ├── document_processor.py
│   │   ├── embedding_service.py
│   │   ├── vector_db_service.py
│   │   └── queue_service.py
│   ├── api/                    # API routes
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── documents.py
│   │   │   ├── search.py
│   │   │   └── chat.py
│   │   └── deps.py             # Dependency injection
│   ├── core/                   # Core utilities
│   │   ├── __init__.py
│   │   ├── exceptions.py
│   │   └── logging.py
│   └── utils/                  # Utility functions
│       ├── __init__.py
│       ├── file_utils.py
│       └── text_utils.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── requirements.txt
├── Dockerfile
└── docker-compose.yml

frontend/
├── src/
│   ├── components/             # Reusable UI components
│   │   ├── DocumentUploader/
│   │   ├── SearchBar/
│   │   ├── ChatInterface/
│   │   └── DocumentList/
│   ├── pages/                  # Page components
│   │   ├── Home.jsx
│   │   ├── Upload.jsx
│   │   ├── Search.jsx
│   │   └── Chat.jsx
│   ├── services/               # API clients
│   │   ├── apiClient.js
│   │   └── documentService.js
│   ├── hooks/                  # Custom React hooks
│   │   └── useDocuments.js
│   ├── utils/                  # Utility functions
│   │   └── helpers.js
│   └── App.jsx
├── public/
├── package.json
├── Dockerfile
└── vercel.json

docs/
└── deployment-guide.md
```

**Structure Decision**: Web application structure selected to support the RAG chatbot requirements with a FastAPI backend serving the API endpoints and a React frontend providing the user interface for document uploads and search functionality.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |

## Phase 0: Research Summary

Completed research on technology stack, file processing pipeline, embedding batch processing, queue systems, and frontend integration. All decisions documented in research.md.

## Phase 1: Design Summary

Data model created with Document, DocumentChunk, and EmbeddingJob entities. API contracts defined for document upload, search, chat, job status, and index rebuild endpoints. Quickstart guide created for local development and deployment.

## Phase 2: Implementation Roadmap

### Phase 2A: Project Setup
1. Set up FastAPI backend with configuration and dependencies
2. Set up React frontend with routing and basic components
3. Configure Docker containers for backend, frontend, and Qdrant
4. Implement basic API structure with dependency injection

### Phase 2B: Ingestion System
1. Implement document upload endpoints with validation
2. Create file loader services for different formats (txt, pdf, docx, md, pptx, xls)
3. Implement document parsing and metadata extraction
4. Add file storage and cleanup mechanisms

### Phase 2C: Embedding Pipeline
1. Integrate Cohere API for embedding generation
2. Implement document chunking strategy
3. Create batch processing system for embeddings
4. Add retry mechanisms and error handling

### Phase 2D: Vector DB Layer & Search
1. Implement Qdrant client and collection management
2. Create embedding storage and retrieval services
3. Implement semantic search functionality
4. Add metadata filtering capabilities

### Phase 2E: RAG & Chat Features
1. Implement RAG pipeline combining search and LLM
2. Create chat endpoint with context retrieval
3. Add source citation functionality
4. Implement hallucination prevention measures

### Phase 2F: Frontend Integration
1. Create document upload UI with progress tracking
2. Implement search interface with results display
3. Create chat interface with conversation history
4. Add job status monitoring for processing tasks

### Phase 2G: Testing & Quality Assurance
1. Write unit tests for all services
2. Create integration tests for API endpoints
3. Implement end-to-end tests for critical workflows
4. Conduct performance testing for search response times

### Phase 2H: Deployment Preparation
1. Finalize Docker configurations for production
2. Create deployment scripts for Railway/Vercel
3. Set up environment-specific configurations
4. Document deployment process and troubleshooting
