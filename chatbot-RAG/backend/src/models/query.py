from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from ..config.database import Base


class Query(Base):
    __tablename__ = "queries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), nullable=False)
    question = Column(Text, nullable=False)
    mode = Column(String(50), nullable=False)  # RAG_MODE or SELECTED_TEXT_ONLY_MODE
    selected_text = Column(Text, nullable=True)  # For selected-text-only mode
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship to Response (one-to-one)
    response = relationship("Response", back_populates="query", uselist=False, cascade="all, delete-orphan")