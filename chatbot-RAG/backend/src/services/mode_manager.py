from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import uuid
from datetime import datetime

from ..models.session import Session as SessionModel
from ..utils.constants import ModeType


class ModeManager:
    def __init__(self, db: Session):
        self.db = db

    async def switch_mode(self, session_id: uuid.UUID, mode: ModeType) -> Optional[Dict[str, Any]]:
        """
        Switches the mode for a given session
        """
        # Check if session exists
        db_session = self.db.query(SessionModel).filter(SessionModel.id == session_id).first()
        
        if not db_session:
            return None
        
        # In a real implementation, we would store the mode in session metadata
        # For now, we'll just return the mode switch result
        if db_session.metadata is None:
            db_session.metadata = {}
        
        db_session.metadata["current_mode"] = mode.value
        db_session.metadata["last_mode_change"] = datetime.now().isoformat()
        
        self.db.commit()
        
        return {
            "mode": mode,
            "session_id": session_id,
            "status": "Mode switched successfully"
        }

    async def get_current_mode(self, session_id: uuid.UUID) -> Optional[Dict[str, Any]]:
        """
        Gets the current mode for a session
        """
        db_session = self.db.query(SessionModel).filter(SessionModel.id == session_id).first()
        
        if not db_session:
            return None
        
        current_mode = ModeType(db_session.metadata.get("current_mode", ModeType.RAG_MODE))
        
        return {
            "session_id": session_id,
            "current_mode": current_mode,
            "last_updated": db_session.metadata.get("last_mode_change")
        }