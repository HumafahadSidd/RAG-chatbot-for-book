import asyncio
from typing import List, Dict, Optional
from uuid import UUID
import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams, PointStruct
from pydantic import BaseModel

from src.config.settings import settings


class DocumentChunkPayload(BaseModel):
    document_id: str
    chunk_index: int
    content: str
    filename: str
    metadata: Optional[Dict] = {}


class VectorDBService:
    def __init__(self):
        self.client = QdrantClient(
            url=settings.vector_db_url,
            prefer_grpc=True
        )
        self.collection_name = "document_chunks"
        self.vector_size = 4096  # Cohere embed-english-v2.0 returns 4096-dim vectors
        
    async def initialize_collection(self):
        """Initialize the collection if it doesn't exist"""
        try:
            collections = await asyncio.get_event_loop().run_in_executor(
                None, self.client.get_collections
            )
            
            collection_exists = any(col.name == self.collection_name for col in collections.collections)
            
            if not collection_exists:
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.client.create_collection(
                        collection_name=self.collection_name,
                        vectors_config=VectorParams(size=self.vector_size, distance=Distance.COSINE),
                    )
                )
                
                # Create payload index for faster filtering
                await asyncio.get_event_loop().run_in_executor(
                    None,
                    lambda: self.client.create_payload_index(
                        collection_name=self.collection_name,
                        field_name="document_id",
                        field_schema=models.PayloadSchemaType.KEYWORD
                    )
                )
        except Exception as e:
            raise Exception(f"Failed to initialize vector database collection: {str(e)}")
    
    async def store_embeddings(self, chunk_ids: List[str], embeddings: List[List[float]], payloads: List[Dict]):
        """Store embeddings in the vector database"""
        try:
            points = [
                PointStruct(
                    id=chunk_id,
                    vector=embedding,
                    payload=payload
                )
                for chunk_id, embedding, payload in zip(chunk_ids, embeddings, payloads)
            ]
            
            await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.upsert(
                    collection_name=self.collection_name,
                    points=points
                )
            )
        except Exception as e:
            raise Exception(f"Failed to store embeddings: {str(e)}")
    
    async def search_similar(self, query_embedding: List[float], top_k: int = 5, filters: Optional[Dict] = None):
        """Search for similar documents based on embedding"""
        try:
            # Prepare filters if provided
            search_filter = None
            if filters:
                conditions = []
                for key, value in filters.items():
                    if isinstance(value, list):
                        conditions.append(
                            models.FieldCondition(
                                key=key,
                                match=models.MatchAny(any=value)
                            )
                        )
                    else:
                        conditions.append(
                            models.FieldCondition(
                                key=key,
                                match=models.MatchValue(value=value)
                            )
                        )
                
                if conditions:
                    search_filter = models.Filter(must=conditions)
            
            results = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_embedding,
                    limit=top_k,
                    query_filter=search_filter
                )
            )
            
            return [
                {
                    "id": result.id,
                    "payload": result.payload,
                    "similarity_score": result.score
                }
                for result in results
            ]
        except Exception as e:
            raise Exception(f"Failed to search similar documents: {str(e)}")
    
    async def get_document_chunks(self, document_id: str):
        """Retrieve all chunks for a specific document"""
        try:
            results = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.scroll(
                    collection_name=self.collection_name,
                    scroll_filter=models.Filter(
                        must=[
                            models.FieldCondition(
                                key="document_id",
                                match=models.MatchValue(value=document_id)
                            )
                        ]
                    ),
                    limit=10000  # Adjust as needed
                )
            )
            
            return [
                {
                    "id": point.id,
                    "payload": point.payload,
                    "vector": point.vector
                }
                for point in results[0]
            ]
        except Exception as e:
            raise Exception(f"Failed to retrieve document chunks: {str(e)}")
    
    async def delete_document(self, document_id: str):
        """Delete all chunks associated with a document"""
        try:
            await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.delete(
                    collection_name=self.collection_name,
                    points_selector=models.FilterSelector(
                        filter=models.Filter(
                            must=[
                                models.FieldCondition(
                                    key="document_id",
                                    match=models.MatchValue(value=document_id)
                                )
                            ]
                        )
                    )
                )
            )
        except Exception as e:
            raise Exception(f"Failed to delete document: {str(e)}")
    
    async def get_total_count(self):
        """Get total number of document chunks in the collection"""
        try:
            count = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.count(
                    collection_name=self.collection_name
                )
            )
            return count
        except Exception as e:
            raise Exception(f"Failed to get total count: {str(e)}")