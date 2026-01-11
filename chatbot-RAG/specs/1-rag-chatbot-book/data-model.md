# Data Model: Integrated RAG Chatbot for Book

**Feature**: 1-rag-chatbot-book
**Date**: 2026-01-09

## Entities

### Query
- **Fields**:
  - id: UUID (primary key)
  - user_id: UUID (optional, for tracking if implemented later)
  - question: Text (the user's question)
  - mode: Enum (RAG_MODE, SELECTED_TEXT_ONLY_MODE)
  - selected_text: Text (optional, for selected-text-only mode)
  - created_at: DateTime
  - session_id: UUID (for conversation context if needed)

### Response
- **Fields**:
  - id: UUID (primary key)
  - query_id: UUID (foreign key to Query)
  - answer: Text (the generated answer)
  - context_used: JSON (details about which context was used)
  - created_at: DateTime
  - tokens_used: Integer (for tracking usage)

### DocumentChunk
- **Fields**:
  - id: UUID (primary key)
  - document_id: UUID (identifier for the source document)
  - content: Text (the chunk content)
  - embedding: Vector (the embedding vector stored in Qdrant)
  - metadata: JSON (source location, page number, etc.)
  - created_at: DateTime

### Session
- **Fields**:
  - id: UUID (primary key)
  - created_at: DateTime
  - last_activity: DateTime
  - metadata: JSON (for future enhancements)

## Relationships
- Query has one Response (one-to-one)
- Session has many Queries (one-to-many)

## Validation Rules
- Query.question: Required, max 1000 characters
- Query.mode: Required, must be one of the allowed modes
- Response.answer: Required, max 5000 characters
- DocumentChunk.content: Required, max 1000 characters for optimal context window

## State Transitions
- Query: No state transitions (immutable once created)
- Response: No state transitions (immutable once created)
- DocumentChunk: No state transitions (immutable once created)