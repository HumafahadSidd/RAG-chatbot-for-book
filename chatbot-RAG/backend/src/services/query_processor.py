from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import uuid
from datetime import datetime

from ..models.query import Query as QueryModel
from ..models.response import Response as ResponseModel
from ..schemas.chat import ChatResponse
from ..utils.constants import ModeType, ResponseConstants
from ..services.vector_retriever import VectorRetriever
from ..services.response_generator import ResponseGenerator
from ..utils.validators import validate_question, validate_selected_text


class QueryProcessor:
    def __init__(self, db: Session):
        self.db = db
        self.vector_retriever = VectorRetriever()
        self.response_generator = ResponseGenerator()

    async def process_query(
        self,
        question: str,
        mode: ModeType,
        selected_text: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Optional[ChatResponse]:
        """
        Process a query based on the active mode
        """
        # Validate inputs
        if not validate_question(question):
            return None
        
        if not validate_selected_text(selected_text):
            return None
        
        # Create query record
        query_record = QueryModel(
            session_id=uuid.UUID(session_id) if session_id else uuid.uuid4(),
            question=question,
            mode=mode.value,
            selected_text=selected_text
        )
        
        self.db.add(query_record)
        self.db.commit()
        self.db.refresh(query_record)
        
        # Process based on mode
        context = []
        context_source = ""
        
        if mode == ModeType.RAG_MODE:
            # Retrieve relevant chunks from vector database
            context = await self.vector_retriever.retrieve_relevant_chunks(question)
            context_source = "vector_db"
        elif mode == ModeType.SELECTED_TEXT_ONLY_MODE:
            # Use only the selected text
            if selected_text:
                context = [{"content": selected_text}]
            context_source = "selected_text"
        
        # Generate response based on context and question
        response_text = await self.response_generator.generate_response(
            question=question,
            context=context,
            mode=mode
        )
        
        # Create response record
        response_record = ResponseModel(
            query_id=query_record.id,
            answer=response_text,
            context_used={"source": context_source, "chunks_count": len(context)},
            tokens_used=len(response_text.split())  # Approximate token count
        )
        
        self.db.add(response_record)
        self.db.commit()
        
        # Return response
        return ChatResponse(
            id=response_record.id,
            answer=response_text,
            mode_used=mode,
            context_used={"source": context_source, "chunks_count": len(context)},
            created_at=datetime.utcnow()
        )