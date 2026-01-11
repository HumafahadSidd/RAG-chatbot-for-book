from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Cohere API Configuration
    cohere_api_key: str
    embedding_model: str = "embed-english-v2.0"
    
    # Vector Database Configuration
    vector_db_url: str = "http://localhost:6333"
    vector_db_local_path: Optional[str] = "./local_qdrant_storage"
    
    # Application Configuration
    max_file_size: int = 52428800  # 50MB in bytes
    chunk_size: int = 1000  # tokens
    chunk_overlap: int = 100  # tokens
    batch_size: int = 10  # documents per batch
    retry_attempts: int = 3
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    
    # File upload configuration
    allowed_extensions: set = {".txt", ".pdf", ".docx", ".md", ".pptx", ".xls", ".xlsx"}
    allowed_mime_types: set = {
        "text/plain",
        "application/pdf", 
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/markdown", 
        "text/x-markdown",
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }
    
    class Config:
        env_file = ".env"


settings = Settings()