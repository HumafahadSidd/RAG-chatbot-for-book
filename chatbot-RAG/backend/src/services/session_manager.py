from sqlalchemy.orm import Session
from typing import Optional
import uuid
from datetime import datetime

from ..models.session import Session as SessionModel
from ..schemas.session import SessionResponse


class SessionManager:
    def __init__(self, db: Session):
        self.db = db

    async def create_session(self) -> SessionResponse:
        """
        Creates a new session in the database
        """
        db_session = SessionModel()
        self.db.add(db_session)
        self.db.commit()
        self.db.refresh(db_session)
        
        # Convert to response model
        return SessionResponse(
            session_id=db_session.id,
            created_at=db_session.created_at,
            last_activity=db_session.last_activity,
            metadata=db_session.metadata
        )

    async def get_session(self, session_id: uuid.UUID) -> Optional[SessionResponse]:
        """
        Retrieves a session by ID
        """
        db_session = self.db.query(SessionModel).filter(SessionModel.id == session_id).first()
        
        if not db_session:
            return None
            
        return SessionResponse(
            session_id=db_session.id,
            created_at=db_session.created_at,
            last_activity=db_session.last_activity,
            metadata=db_session.metadata
        )