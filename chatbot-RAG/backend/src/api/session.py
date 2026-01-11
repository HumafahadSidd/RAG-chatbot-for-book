from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from ..models.session import Session as SessionModel
from ..config.database import get_db
from ..schemas.session import SessionCreate, SessionResponse
from ..services.session_manager import SessionManager

router = APIRouter()


@router.post("/session/new", response_model=SessionResponse)
async def create_session(db: Session = Depends(get_db)):
    """
    Create a new session
    """
    session_manager = SessionManager(db)
    return await session_manager.create_session()


@router.get("/session/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str, db: Session = Depends(get_db)):
    """
    Get session details
    """
    try:
        session_uuid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    session_manager = SessionManager(db)
    session = await session_manager.get_session(session_uuid)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session