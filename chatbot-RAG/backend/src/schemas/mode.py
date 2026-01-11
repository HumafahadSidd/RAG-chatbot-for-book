from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from ..utils.constants import ModeType


class ModeSwitchRequest(BaseModel):
    mode: ModeType
    session_id: str


class ModeSwitchResponse(BaseModel):
    mode: ModeType
    session_id: str
    status: str


class CurrentModeResponse(BaseModel):
    session_id: str
    current_mode: ModeType
    last_updated: Optional[str] = None