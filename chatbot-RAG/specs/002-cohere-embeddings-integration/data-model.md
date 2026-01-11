# Data Model: Cohere Embeddings Integration

## Core Entities

### Document
- **id**: UUID (primary key)
- **filename**: String (original file name)
- **file_path**: String (storage location)
- **file_size**: Integer (size in bytes)
- **mime_type**: String (file type)
- **checksum**: String (MD5 hash for integrity)
- **status**: Enum (processing, processed, failed, archived)
- **created_at**: DateTime
- **updated_at**: DateTime
- **metadata**: JSON (extracted document metadata)
- **chunk_count**: Integer (number of chunks created)

### DocumentChunk
- **id**: UUID (primary key)
- **document_id**: UUID (foreign key to Document)
- **content**: Text (chunk text content)
- **chunk_index**: Integer (order in original document)
- **token_count**: Integer (estimated token count)
- **embedding_vector**: Array<Float> (Cohere embedding vector)
- **created_at**: DateTime
- **metadata**: JSON (chunk-specific metadata, e.g., page number for PDFs)

### EmbeddingJob
- **id**: UUID (primary key)
- **document_ids**: Array<UUID> (documents to process)
- **status**: Enum (pending, in_progress, completed, failed)
- **total_chunks**: Integer (total chunks to process)
- **processed_chunks**: Integer (chunks successfully processed)
- **failed_chunks**: Integer (chunks that failed processing)
- **created_at**: DateTime
- **started_at**: DateTime
- **completed_at**: DateTime
- **error_message**: Text (if job failed)

### VectorSearchResult
- **document_chunk**: DocumentChunk (the matching chunk)
- **similarity_score**: Float (cosine similarity score)
- **rank**: Integer (position in results)

## Vector Database Schema (Qdrant)

### Collection: document_chunks
- **Vectors Config**: 
  - Size: 4096 (for Cohere embed-english-v2.0 model)
  - Distance: Cosine
- **Payload Schema**:
  - document_id: Keyword
  - chunk_index: Integer
  - content: Text
  - filename: Keyword
  - created_at: DateTime

## Relationships
- Document (1) → (Many) DocumentChunk
- EmbeddingJob (1) → (Many) DocumentChunk (through document_ids)

## Validation Rules
- Document.filename must not be empty
- Document.mime_type must be one of: 'text/plain', 'application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/markdown', 'application/vnd.ms-powerpoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation', 'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
- Document.file_size must be <= 50MB
- DocumentChunk.content must be <= 2000 tokens
- DocumentChunk.chunk_index must be >= 0
- EmbeddingJob.status must be one of the defined enum values