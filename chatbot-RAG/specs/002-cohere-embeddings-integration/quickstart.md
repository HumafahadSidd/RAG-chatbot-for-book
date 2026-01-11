# Quickstart Guide: Cohere Embeddings Integration

## Prerequisites

- Python 3.9+
- Docker and Docker Compose (for containerized deployment)
- Cohere API key
- Node.js 18+ (for frontend development)

## Local Development Setup

### 1. Clone and Initialize
```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env and add your Cohere API key
```

### 3. Vector Database Setup
```bash
# Option A: Using Docker (recommended for local development)
docker-compose up -d qdrant

# Option B: Using local installation
# Follow Qdrant installation guide: https://qdrant.tech/documentation/guides/installation/
```

### 4. Run the Application
```bash
# Start the backend server
python -m src.main

# The API will be available at http://localhost:8000
```

## Configuration

### Environment Variables
Create a `.env` file in the backend directory with the following:

```env
COHERE_API_KEY=your_cohere_api_key_here
VECTOR_DB_URL=http://localhost:6333  # Qdrant default URL
VECTOR_DB_LOCAL_PATH=./local_qdrant_storage  # For local persistence
EMBEDDING_MODEL=embed-english-v2.0
MAX_FILE_SIZE=52428800  # 50MB in bytes
CHUNK_SIZE=1000  # tokens
CHUNK_OVERLAP=100  # tokens
BATCH_SIZE=10  # documents per batch
RETRY_ATTEMPTS=3
```

## Basic Usage

### 1. Upload a Document
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer your-token-if-required" \
  -F "file=@path/to/your/document.pdf"
```

### 2. Perform a Semantic Search
```bash
curl -X POST "http://localhost:8000/api/v1/search" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-token-if-required" \
  -d '{
    "query": "your search query",
    "top_k": 5
  }'
```

### 3. Chat with RAG
```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-token-if-required" \
  -d '{
    "message": "your question",
    "history": []
  }'
```

## Docker Deployment

### Build and Run
```bash
# From the project root
docker-compose build
docker-compose up -d
```

The application will be available at `http://localhost:8000`.

## Production Deployment

### Railway Deployment
1. Connect your GitHub repository to Railway
2. Add the required environment variables in the Railway dashboard
3. Deploy the backend service

### Vercel Frontend Deployment
1. Navigate to the frontend directory
2. Link your Vercel account
3. Deploy the frontend application

## Troubleshooting

### Common Issues
- **Cohere API Error**: Verify your API key is correct and has sufficient quota
- **Vector DB Connection**: Ensure Qdrant is running and accessible at the configured URL
- **Large File Upload**: Check that the file size is within the configured limit
- **Slow Search**: Verify that documents have been properly indexed

### Useful Commands
```bash
# Check backend logs
docker-compose logs backend

# Check vector database logs
docker-compose logs qdrant

# Run tests
python -m pytest tests/
```