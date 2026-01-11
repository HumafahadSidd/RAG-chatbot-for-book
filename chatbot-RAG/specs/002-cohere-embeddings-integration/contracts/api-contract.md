# API Contract: Cohere Embeddings Integration

## Document Upload Endpoint
**POST** `/api/v1/documents/upload`

Uploads a document for processing and embedding.

### Request
- **Headers**:
  - `Authorization: Bearer {token}` (if authentication required)
  - `Content-Type: multipart/form-data`
- **Body**:
  - `file`: File object (supports .txt, .pdf, .docx, .md, .pptx, .xls, .xlsx)
  - `metadata`: JSON object (optional additional metadata)

### Response
- **200 OK**:
  ```json
  {
    "success": true,
    "document_id": "uuid",
    "filename": "document.pdf",
    "file_size": 123456,
    "status": "processing"
  }
  ```
- **400 Bad Request**:
  ```json
  {
    "success": false,
    "error": "Invalid file format"
  }
  ```
- **413 Payload Too Large**:
  ```json
  {
    "success": false,
    "error": "File too large, maximum 50MB allowed"
  }
  ```

## Bulk Document Upload Endpoint
**POST** `/api/v1/documents/upload-bulk`

Uploads multiple documents for processing and embedding.

### Request
- **Headers**:
  - `Authorization: Bearer {token}` (if authentication required)
  - `Content-Type: multipart/form-data`
- **Body**:
  - `files[]`: Array of File objects
  - `metadata`: JSON object (optional additional metadata applied to all files)

### Response
- **200 OK**:
  ```json
  {
    "success": true,
    "job_id": "uuid",
    "uploaded_documents": [
      {
        "document_id": "uuid",
        "filename": "document1.pdf",
        "status": "processing"
      },
      {
        "document_id": "uuid",
        "filename": "document2.docx",
        "status": "processing"
      }
    ]
  }
  ```

## Search Endpoint
**POST** `/api/v1/search`

Performs semantic search on indexed documents.

### Request
- **Headers**:
  - `Authorization: Bearer {token}` (if authentication required)
  - `Content-Type: application/json`
- **Body**:
  ```json
  {
    "query": "search query text",
    "top_k": 5,
    "filters": {
      "date_range": {
        "start": "2023-01-01",
        "end": "2023-12-31"
      },
      "document_types": ["pdf", "docx"]
    }
  }
  ```

### Response
- **200 OK**:
  ```json
  {
    "success": true,
    "query": "search query text",
    "results": [
      {
        "id": "chunk-uuid",
        "document_id": "document-uuid",
        "filename": "document.pdf",
        "content": "relevant chunk text...",
        "similarity_score": 0.87,
        "rank": 1
      }
    ],
    "total_results": 1,
    "execution_time_ms": 123
  }
  ```

## Chat Endpoint with RAG
**POST** `/api/v1/chat`

Provides chat functionality with RAG (retrieval augmented generation).

### Request
- **Headers**:
  - `Authorization: Bearer {token}` (if authentication required)
  - `Content-Type: application/json`
- **Body**:
  ```json
  {
    "message": "user question",
    "context_docs": ["doc-uuid-1", "doc-uuid-2"], // optional, restrict to specific docs
    "history": [  // optional, previous conversation history
      {"role": "user", "content": "previous question"},
      {"role": "assistant", "content": "previous answer"}
    ]
  }
  ```

### Response
- **200 OK**:
  ```json
  {
    "success": true,
    "response": "AI-generated response based on retrieved context",
    "sources": [
      {
        "document_id": "uuid",
        "filename": "document.pdf",
        "page": 5,
        "excerpt": "relevant excerpt..."
      }
    ],
    "execution_time_ms": 456
  }
  ```

## Job Status Endpoint
**GET** `/api/v1/jobs/{job_id}`

Checks the status of a document processing job.

### Request
- **Headers**:
  - `Authorization: Bearer {token}` (if authentication required)

### Response
- **200 OK**:
  ```json
  {
    "job_id": "uuid",
    "status": "completed",
    "total_chunks": 50,
    "processed_chunks": 50,
    "failed_chunks": 0,
    "created_at": "2023-01-01T00:00:00Z",
    "started_at": "2023-01-01T00:01:00Z",
    "completed_at": "2023-01-01T00:02:00Z"
  }
  ```

## Rebuild Index Endpoint
**POST** `/api/v1/index/rebuild`

Rebuilds the entire vector index from scratch.

### Request
- **Headers**:
  - `Authorization: Bearer {token}` (if authentication required)
  - `Content-Type: application/json`
- **Body**:
  ```json
  {
    "force_rebuild": true  // if true, removes existing index first
  }
  ```

### Response
- **200 OK**:
  ```json
  {
    "success": true,
    "job_id": "uuid",
    "message": "Index rebuild job started"
  }
  ```