# Research: Integrated RAG Chatbot for Book

**Feature**: 1-rag-chatbot-book
**Date**: 2026-01-09

## Overview
Research document for implementing a RAG chatbot with dual-mode operation for a Docusaurus book website.

## Technology Decisions

### Decision: Backend Framework Choice
**Rationale**: FastAPI was selected due to its async support, automatic API documentation, and strong Pydantic integration, which is ideal for handling LLM requests and data validation.
**Alternatives considered**: Flask, Django - rejected due to less optimal async support for I/O-heavy LLM operations.

### Decision: Vector Database Integration
**Rationale**: Qdrant Cloud was selected as specified in the requirements, offering managed vector storage with similarity search capabilities needed for RAG functionality.
**Alternatives considered**: Pinecone, Weaviate, ChromaDB - not selected as Qdrant was specified in requirements.

### Decision: SQL Database for Metadata
**Rationale**: Neon Serverless Postgres was selected as specified in requirements, providing serverless scaling and compatibility with existing PostgreSQL tools.
**Alternatives considered**: Supabase, PlanetScale - not selected as Neon was specified in requirements.

### Decision: Frontend Integration Method
**Rationale**: The chatbot will be integrated into the Docusaurus website via a React component that communicates with the backend API.
**Alternatives considered**: Standalone iframe, direct HTML embedding - rejected as React component offers better interactivity and maintainability.

## Unknowns Resolved

### RAG Implementation Approach
**Question**: How to implement the RAG functionality efficiently?
**Answer**: Using LangChain or similar framework to handle document loading, chunking, embedding, and retrieval-augmented generation.

### Selected-Text-Only Mode Implementation
**Question**: How to ensure the LLM only uses selected text without accessing broader context?
**Answer**: By passing only the selected text as context to the LLM prompt, with clear instructions in the system message to disregard any knowledge outside this context.

### Mode Switching Mechanism
**Question**: How to implement seamless switching between RAG and selected-text-only modes?
**Answer**: Through a mode parameter in the API request that determines the processing pipeline to use.

## Architecture Patterns

### Microservice Architecture
The system follows a microservice pattern with distinct components for ingestion, retrieval, and generation, allowing for independent scaling and maintenance.

### Event-Driven Processing
For document ingestion, an event-driven approach will be used to process book content and store embeddings in the vector database asynchronously.

## Best Practices Applied

### Security
- API keys and credentials stored in environment variables
- Rate limiting to prevent abuse
- Input sanitization to prevent prompt injection attacks

### Performance
- Caching of frequent queries
- Async processing for I/O-bound operations
- Efficient vector search with Qdrant

### Reliability
- Comprehensive error handling
- Graceful degradation when context is insufficient
- Monitoring and logging for debugging