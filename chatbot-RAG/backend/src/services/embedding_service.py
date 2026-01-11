import asyncio
from typing import List, Dict, Any, Optional
from uuid import UUID
import time

from src.services.cohere_service import CohereService
from src.services.vector_db_service import VectorDBService
from src.core.logging import get_logger
from src.config.settings import settings


logger = get_logger(__name__)


class EmbeddingService:
    def __init__(self):
        self.cohere_service = CohereService()
        self.vector_db_service = VectorDBService()

    async def process_document_batch(
        self,
        document_ids: List[str],
        texts: List[str],
        metadata_list: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Process a batch of documents: embed and store in vector database
        """
        start_time = time.time()
        logger.info(f"Starting batch processing for {len(document_ids)} documents")
        
        try:
            # Generate embeddings for all texts in the batch
            embeddings = await self.cohere_service.batch_embed_texts(
                texts,
                batch_size=settings.batch_size
            )
            
            # Prepare payloads for vector database
            chunk_ids = []
            payloads = []
            
            for i, (doc_id, text, metadata) in enumerate(zip(document_ids, texts, metadata_list)):
                chunk_id = f"{doc_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                
                payload = {
                    "document_id": doc_id,
                    "chunk_index": i,
                    "content": text,
                    "filename": metadata.get("filename", ""),
                    "metadata": metadata
                }
                payloads.append(payload)
            
            # Store embeddings in vector database
            await self.vector_db_service.store_embeddings(
                chunk_ids=chunk_ids,
                embeddings=embeddings,
                payloads=payloads
            )
            
            execution_time = round(time.time() - start_time, 2)
            logger.info(f"Batch processing completed in {execution_time}s for {len(document_ids)} documents")
            
            return {
                "success": True,
                "processed_count": len(document_ids),
                "execution_time": execution_time,
                "chunk_ids": chunk_ids
            }
            
        except Exception as e:
            execution_time = round(time.time() - start_time, 2)
            logger.error(f"Batch processing failed after {execution_time}s: {str(e)}")
            raise e

    async def process_text_chunks(
        self,
        document_id: str,
        chunks: List[str],
        filename: str
    ) -> Dict[str, Any]:
        """
        Process text chunks for a single document
        """
        start_time = time.time()
        logger.info(f"Processing {len(chunks)} chunks for document {document_id}")
        
        try:
            # Generate embeddings for all chunks
            embeddings = await self.cohere_service.batch_embed_texts(
                chunks,
                batch_size=settings.batch_size
            )
            
            # Prepare payloads for vector database
            chunk_ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
            payloads = []
            
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                payload = {
                    "document_id": document_id,
                    "chunk_index": i,
                    "content": chunk,
                    "filename": filename,
                    "metadata": {
                        "token_count": len(chunk.split())  # Rough token estimation
                    }
                }
                payloads.append(payload)
            
            # Store embeddings in vector database
            await self.vector_db_service.store_embeddings(
                chunk_ids=chunk_ids,
                embeddings=embeddings,
                payloads=payloads
            )
            
            execution_time = round(time.time() - start_time, 2)
            logger.info(f"Processed {len(chunks)} chunks for document {document_id} in {execution_time}s")
            
            return {
                "success": True,
                "document_id": document_id,
                "chunk_count": len(chunks),
                "execution_time": execution_time
            }
            
        except Exception as e:
            execution_time = round(time.time() - start_time, 2)
            logger.error(f"Failed to process chunks for document {document_id} after {execution_time}s: {str(e)}")
            raise e