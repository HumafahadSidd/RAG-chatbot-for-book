from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UUID
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from ..config.database import Base


class Session(Base):
    __tablename__ = "sessions"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True), onupdate=func.now())


class Query(Base):
    __tablename__ = "queries"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(PostgresUUID(as_uuid=True), ForeignKey("sessions.id"))
    question = Column(Text, nullable=False)
    mode = Column(String(50), nullable=False)  # RAG_MODE or SELECTED_TEXT_ONLY_MODE
    selected_text = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    session = relationship("Session", back_populates="queries")


class Response(Base):
    __tablename__ = "responses"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_id = Column(PostgresUUID(as_uuid=True), ForeignKey("queries.id"))
    answer = Column(Text, nullable=False)
    context_used = Column(String, nullable=True)  # JSON string of context used
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    query = relationship("Query", back_populates="responses")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    content = Column(Text, nullable=False)
    metadata = Column(String, nullable=True)  # JSON string of metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    session = relationship("Session", back_populates="queries")


# Add relationships to parent models
Session.queries = relationship("Query", back_populates="session")
Query.responses = relationship("Response", back_populates="query")