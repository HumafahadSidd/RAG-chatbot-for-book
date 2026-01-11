from pydantic import BaseModel
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from ..utils.constants import ModeType


class ChatRequest(BaseModel):
    question: str
    mode: ModeType
    selected_text: Optional[str] = None
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    id: UUID
    answer: str
    mode_used: ModeType
    context_used: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    session_id: str
    history: list[Dict[str, Any]]