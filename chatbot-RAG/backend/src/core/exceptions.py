class CohereAPIError(Exception):
    """Custom exception for Cohere API errors"""
    pass


class DocumentProcessingError(Exception):
    """Custom exception for document processing errors"""
    pass


class VectorDBError(Exception):
    """Custom exception for vector database errors"""
    pass