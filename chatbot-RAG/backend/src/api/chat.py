from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from ..schemas.chat import ChatRequest, ChatResponse
from ..config.database import get_db
from ..services.query_processor import QueryProcessor
from ..services.session_manager import SessionManager

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Process user query and return response
    """
    # Validate the request
    if not request.question or len(request.question.strip()) == 0:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    # Create session if not provided
    session_id = request.session_id
    if not session_id:
        session_manager = SessionManager(db)
        new_session = await session_manager.create_session()
        session_id = str(new_session.session_id)
    else:
        # Validate session ID format if provided
        try:
            uuid.UUID(session_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # Process the query
    processor = QueryProcessor(db)
    response = await processor.process_query(
        question=request.question,
        mode=request.mode,
        selected_text=request.selected_text,
        session_id=session_id
    )
    
    if response is None:
        raise HTTPException(status_code=500, detail="Failed to process query")
    
    return response


@router.get("/chat/history/{session_id}")
async def get_chat_history(session_id: str, db: Session = Depends(get_db)):
    """
    Retrieve conversation history for a session
    """
    try:
        session_uuid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # TODO: Implement history retrieval
    # This would typically query the database for all queries/responses for this session
    return {"session_id": session_id, "history": []}