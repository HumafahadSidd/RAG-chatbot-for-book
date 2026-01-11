from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from typing import List, Optional
import uuid
import time
from pathlib import Path

from src.models.document import Document, DocumentCreate
from src.models.search import DocumentUploadResponse
from src.services.document_processor import DocumentProcessor
from src.utils.file_utils import get_file_info, validate_file_size, sanitize_filename
from src.config.settings import settings
from src.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Upload a document for processing and embedding
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not supported. Allowed types: {', '.join(settings.allowed_extensions)}"
            )
        
        # Create a temporary file to get file info
        file_content = await file.read()
        file_size = len(file_content)
        
        # Validate file size
        if file_size > settings.max_file_size:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size is {settings.max_file_size} bytes."
            )
        
        # Sanitize filename
        sanitized_filename = sanitize_filename(file.filename)
        
        # Generate document ID
        document_id = str(uuid.uuid4())
        
        # Create document record
        document = DocumentCreate(
            filename=sanitized_filename,
            file_size=file_size,
            mime_type=file.content_type,
            status="processing"
        )
        
        # Initialize document processor
        processor = DocumentProcessor()

        # Queue document processing with retry mechanism
        job_id = await processor.queue_document_processing(
            document_id,
            sanitized_filename,
            file_content
        )
        
        response = DocumentUploadResponse(
            success=True,
            document_id=document_id,
            filename=sanitized_filename,
            file_size=file_size,
            status="processing"
        )
        
        logger.info(f"Document {document_id} uploaded successfully, processing started")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Document upload failed: {str(e)}")


@router.post("/upload-bulk")
async def bulk_upload_documents(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Upload multiple documents for processing and embedding
    """
    try:
        logger.info(f"Received bulk upload request for {len(files)} files")
        
        upload_results = []
        document_ids = []
        
        for file in files:
            # Validate file extension
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in settings.allowed_extensions:
                upload_results.append({
                    "filename": file.filename,
                    "status": "failed",
                    "error": f"File type {file_ext} not supported"
                })
                continue
            
            # Read file content
            file_content = await file.read()
            file_size = len(file_content)
            
            # Validate file size
            if file_size > settings.max_file_size:
                upload_results.append({
                    "filename": file.filename,
                    "status": "failed", 
                    "error": f"File too large. Maximum size is {settings.max_file_size} bytes."
                })
                continue
            
            # Sanitize filename
            sanitized_filename = sanitize_filename(file.filename)
            
            # Generate document ID
            document_id = str(uuid.uuid4())
            document_ids.append(document_id)
            
            # Initialize document processor
            processor = DocumentProcessor()

            # Queue document processing with retry mechanism
            job_id = await processor.queue_document_processing(
                document_id,
                sanitized_filename,
                file_content
            )
            
            upload_results.append({
                "document_id": document_id,
                "filename": sanitized_filename,
                "status": "processing"
            })
        
        logger.info(f"Bulk upload initiated for {len(document_ids)} documents")
        return {
            "success": True,
            "job_id": str(uuid.uuid4()),
            "uploaded_documents": upload_results
        }
        
    except Exception as e:
        logger.error(f"Bulk document upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Bulk document upload failed: {str(e)}")