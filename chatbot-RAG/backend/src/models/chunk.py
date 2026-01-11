from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class DocumentChunkBase(BaseModel):
    document_id: UUID
    content: str
    chunk_index: int
    token_count: Optional[int] = 0
    embedding_vector: Optional[list] = None
    metadata: Optional[Dict[str, Any]] = {}


class DocumentChunkCreate(DocumentChunkBase):
    pass


class DocumentChunkUpdate(BaseModel):
    embedding_vector: Optional[list] = None
    metadata: Optional[Dict[str, Any]] = None


class DocumentChunk(DocumentChunkBase):
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            UUID: str,
            datetime: lambda dt: dt.isoformat()
        }