from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    filters: Optional[Dict[str, Any]] = {}


class SearchResult(BaseModel):
    id: str
    document_id: str
    filename: str
    content: str
    similarity_score: float
    rank: int


class SearchResponse(BaseModel):
    success: bool
    query: str
    results: List[SearchResult]
    total_results: int
    execution_time_ms: float


class ChatRequest(BaseModel):
    message: str
    context_docs: Optional[List[str]] = []
    history: Optional[List[Dict[str, str]]] = []


class SourceDocument(BaseModel):
    document_id: str
    filename: str
    page: Optional[int] = None
    excerpt: str


class ChatResponse(BaseModel):
    success: bool
    response: str
    sources: List[SourceDocument]
    execution_time_ms: float


class DocumentUploadResponse(BaseModel):
    success: bool
    document_id: str
    filename: str
    file_size: int
    status: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    total_chunks: int
    processed_chunks: int
    failed_chunks: int
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    error_message: Optional[str] = None