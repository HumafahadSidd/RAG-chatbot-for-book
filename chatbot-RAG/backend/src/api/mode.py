from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from ..schemas.mode import ModeSwitchRequest, ModeSwitchResponse, CurrentModeResponse
from ..config.database import get_db
from ..services.mode_manager import ModeManager

router = APIRouter()


@router.post("/mode/switch", response_model=ModeSwitchResponse)
async def switch_mode(request: ModeSwitchRequest, db: Session = Depends(get_db)):
    """
    Switches the active mode of the chatbot
    """
    try:
        session_id = uuid.UUID(request.session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    mode_manager = ModeManager(db)
    result = await mode_manager.switch_mode(session_id, request.mode)
    
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return ModeSwitchResponse(
        mode=result["mode"],
        session_id=str(result["session_id"]),
        status=result["status"]
    )


@router.get("/mode/current/{session_id}", response_model=CurrentModeResponse)
async def get_current_mode(session_id: str, db: Session = Depends(get_db)):
    """
    Gets the current mode for a session
    """
    try:
        session_uuid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    mode_manager = ModeManager(db)
    result = await mode_manager.get_current_mode(session_uuid)
    
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return CurrentModeResponse(
        session_id=str(result["session_id"]),
        current_mode=result["current_mode"],
        last_updated=result.get("last_updated")
    )