# API Contract: RAG Chatbot Service

**Feature**: 1-rag-chatbot-book
**Date**: 2026-01-09

## Overview
API contract for the RAG Chatbot service that supports both RAG mode and selected-text-only mode.

## Endpoints

### POST /api/chat
Initiates a chat interaction with the RAG chatbot.

#### Request
```json
{
  "question": "What is the main concept discussed in chapter 3?",
  "mode": "RAG_MODE",
  "selected_text": "Optional text selected by the user for SELECTED_TEXT_ONLY_MODE",
  "session_id": "Optional session identifier"
}
```

#### Request Parameters
- `question`: (required) The question to ask the chatbot
- `mode`: (required) Either "RAG_MODE" or "SELECTED_TEXT_ONLY_MODE"
- `selected_text`: (optional) Text selected by the user for selected-text-only mode
- `session_id`: (optional) Session identifier for conversation context

#### Response
```json
{
  "id": "response-uuid",
  "answer": "The main concept discussed in chapter 3 is...",
  "mode_used": "RAG_MODE",
  "context_used": {
    "source": "vector_db" // or "selected_text"
  },
  "created_at": "2026-01-09T10:00:00Z"
}
```

#### Error Responses
- `400 Bad Request`: Invalid request parameters
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Processing error

### POST /api/switch-mode
Switches the active mode of the chatbot.

#### Request
```json
{
  "mode": "RAG_MODE",
  "session_id": "session-uuid"
}
```

#### Request Parameters
- `mode`: (required) Either "RAG_MODE" or "SELECTED_TEXT_ONLY_MODE"
- `session_id`: (required) Session identifier

#### Response
```json
{
  "mode": "RAG_MODE",
  "session_id": "session-uuid",
  "status": "Mode switched successfully"
}
```

### GET /api/session/{session_id}
Retrieves session information.

#### Response
```json
{
  "session_id": "session-uuid",
  "current_mode": "RAG_MODE",
  "created_at": "2026-01-09T10:00:00Z",
  "last_activity": "2026-01-09T10:05:00Z"
}
```

## Authentication
No authentication required for this implementation (as specified in requirements).

## Rate Limiting
- 100 requests per hour per IP address
- 10 requests per minute per IP address