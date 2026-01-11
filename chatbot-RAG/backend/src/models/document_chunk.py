from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
import uuid

from ..config.database import Base


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), nullable=False)  # Identifier for the source document
    content = Column(Text, nullable=False)  # The chunk content
    metadata = Column(JSONB, nullable=True)  # Source location, page number, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())