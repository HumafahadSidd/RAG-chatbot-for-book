import asyncio
import tempfile
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from uuid import UUID
import PyPDF2
from docx import Document as DocxDocument
from pptx import Presentation
import pandas as pd
from langchain.document_loaders import (
    TextLoader,
    UnstructuredMarkdownLoader,
    UnstructuredHTMLLoader,
    UnstructuredExcelLoader
)
from langchain.text_splitter import RecursiveCharacterTextSplitter

from src.core.exceptions import DocumentProcessingError
from src.core.logging import get_logger
from src.services.cohere_service import CohereService
from src.services.vector_db_service import VectorDBService
from src.services.queue_service import queue_service
from src.models.document import Document, DocumentCreate, DocumentUpdate
from src.models.chunk import DocumentChunk, DocumentChunkCreate
from src.utils.text_utils import chunk_text, estimate_token_count
from src.config.settings import settings


logger = get_logger(__name__)


class DocumentProcessor:
    def __init__(self):
        self.cohere_service = CohereService()
        self.vector_db_service = VectorDBService()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
        )

    async def process_uploaded_document(
        self,
        document_id: str,
        filename: str,
        file_content: bytes
    ):
        """
        Process an uploaded document: parse, chunk, embed, and store
        """
        try:
            logger.info(f"Starting processing for document {document_id}: {filename}")

            # Create a temporary file to work with
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(filename).suffix) as tmp_file:
                tmp_file.write(file_content)
                temp_path = tmp_file.name

            try:
                # Extract text from the document based on its type
                extracted_text = await self.extract_text_from_file(temp_path, filename)

                # Chunk the text
                chunks = chunk_text(extracted_text, settings.chunk_size, settings.chunk_overlap)

                logger.info(f"Document {document_id} split into {len(chunks)} chunks")

                # Generate embeddings for all chunks
                embeddings = await self.cohere_service.batch_embed_texts(chunks)

                # Prepare payloads for vector database
                chunk_ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
                payloads = []

                for i, chunk in enumerate(chunks):
                    payload = {
                        "document_id": document_id,
                        "chunk_index": i,
                        "content": chunk,
                        "filename": filename,
                        "metadata": {
                            "token_count": estimate_token_count(chunk)
                        }
                    }
                    payloads.append(payload)

                # Store embeddings in vector database
                await self.vector_db_service.store_embeddings(
                    chunk_ids=chunk_ids,
                    embeddings=embeddings,
                    payloads=payloads
                )

                logger.info(f"Successfully processed and stored document {document_id} with {len(chunks)} chunks")

            finally:
                # Clean up temporary file
                if os.path.exists(temp_path):
                    os.unlink(temp_path)

        except Exception as e:
            logger.error(f"Error processing document {document_id}: {str(e)}")
            raise DocumentProcessingError(f"Failed to process document {document_id}: {str(e)}")

    async def queue_document_processing(
        self,
        document_id: str,
        filename: str,
        file_content: bytes
    ):
        """
        Queue a document for processing with retry mechanism
        """
        job_id = await queue_service.submit_job(
            self.process_uploaded_document,
            document_id,
            filename,
            file_content,
            job_id=f"doc_proc_{document_id}"
        )
        return job_id

    async def extract_text_from_file(self, file_path: str, filename: str) -> str:
        """
        Extract text from a file based on its extension
        """
        try:
            file_ext = Path(filename).suffix.lower()
            logger.info(f"Extracting text from {filename} (extension: {file_ext})")
            
            if file_ext == ".txt":
                loader = TextLoader(file_path, encoding='utf-8')
                documents = loader.load()
                return " ".join([doc.page_content for doc in documents])
            
            elif file_ext == ".pdf":
                return await self._extract_text_from_pdf(file_path)
            
            elif file_ext in [".docx", ".doc"]:
                return await self._extract_text_from_docx(file_path)
            
            elif file_ext in [".md", ".markdown"]:
                loader = UnstructuredMarkdownLoader(file_path)
                documents = loader.load()
                return " ".join([doc.page_content for doc in documents])
            
            elif file_ext in [".pptx", ".ppt"]:
                return await self._extract_text_from_pptx(file_path)
            
            elif file_ext in [".xls", ".xlsx"]:
                return await self._extract_text_from_excel(file_path)
            
            else:
                raise DocumentProcessingError(f"Unsupported file type: {file_ext}")
                
        except Exception as e:
            logger.error(f"Error extracting text from {filename}: {str(e)}")
            raise DocumentProcessingError(f"Failed to extract text from {filename}: {str(e)}")

    async def _extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from a PDF file
        """
        loop = asyncio.get_event_loop()
        text = await loop.run_in_executor(None, self._sync_extract_text_from_pdf, file_path)
        return text

    def _sync_extract_text_from_pdf(self, file_path: str) -> str:
        """
        Synchronous helper for PDF text extraction
        """
        text = ""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text

    async def _extract_text_from_docx(self, file_path: str) -> str:
        """
        Extract text from a DOCX file
        """
        loop = asyncio.get_event_loop()
        text = await loop.run_in_executor(None, self._sync_extract_text_from_docx, file_path)
        return text

    def _sync_extract_text_from_docx(self, file_path: str) -> str:
        """
        Synchronous helper for DOCX text extraction
        """
        doc = DocxDocument(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    async def _extract_text_from_pptx(self, file_path: str) -> str:
        """
        Extract text from a PPTX file
        """
        loop = asyncio.get_event_loop()
        text = await loop.run_in_executor(None, self._sync_extract_text_from_pptx, file_path)
        return text

    def _sync_extract_text_from_pptx(self, file_path: str) -> str:
        """
        Synchronous helper for PPTX text extraction
        """
        prs = Presentation(file_path)
        text = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text.append(shape.text)
        return "\n".join(text)

    async def _extract_text_from_excel(self, file_path: str) -> str:
        """
        Extract text from an Excel file
        """
        loop = asyncio.get_event_loop()
        text = await loop.run_in_executor(None, self._sync_extract_text_from_excel, file_path)
        return text

    def _sync_extract_text_from_excel(self, file_path: str) -> str:
        """
        Synchronous helper for Excel text extraction
        """
        # Read all sheets and concatenate their content
        excel_file = pd.ExcelFile(file_path)
        text_parts = []
        
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            text_parts.append(f"Sheet: {sheet_name}\n{df.to_string()}")
        
        return "\n\n".join(text_parts)