from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from uuid import UUID


class SessionCreate(BaseModel):
    metadata: Optional[dict] = None


class SessionResponse(BaseModel):
    session_id: UUID
    created_at: datetime
    last_activity: datetime
    metadata: Optional[dict] = None

    class Config:
        from_attributes = True