from typing import Optional
from pydantic import BaseModel, validator
from ..utils.constants import ModeType


def validate_mode(mode: str) -> bool:
    """
    Validates if the provided mode is one of the allowed modes
    """
    try:
        ModeType(mode)
        return True
    except ValueError:
        return False


def validate_question(question: str) -> bool:
    """
    Validates the question string
    """
    if not question or len(question.strip()) == 0:
        return False
    if len(question) > 1000:  # Max 1000 characters as per data model
        return False
    return True


def validate_selected_text(selected_text: Optional[str]) -> bool:
    """
    Validates the selected text
    """
    if selected_text is None:
        return True  # selected_text is optional
    if len(selected_text) > 1000:  # Max 1000 characters as per data model
        return False
    return True


def validate_response(answer: str) -> bool:
    """
    Validates the response answer
    """
    if not answer or len(answer.strip()) == 0:
        return False
    if len(answer) > 5000:  # Max 5000 characters as per data model
        return False
    return True