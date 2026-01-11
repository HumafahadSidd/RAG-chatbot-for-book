from enum import Enum


class ModeType(str, Enum):
    RAG_MODE = "RAG_MODE"
    SELECTED_TEXT_ONLY_MODE = "SELECTED_TEXT_ONLY_MODE"


class ResponseConstants:
    NO_ANSWER_MESSAGE = "The answer is not available in the provided text."