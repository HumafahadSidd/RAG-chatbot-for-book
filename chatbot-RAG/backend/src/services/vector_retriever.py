from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.http import models
from ..config.settings import settings
import openai
import asyncio


class VectorRetriever:
    def __init__(self):
        # Initialize Qdrant client
        self.client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            prefer_grpc=True
        )
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        
        # Initialize OpenAI client
        openai.api_key = settings.OPENAI_API_KEY

    async def retrieve_relevant_chunks(self, query_text: str) -> List[Dict[str, Any]]:
        """
        Retrieve relevant document chunks from the vector database based on the query
        """
        try:
            # Generate embedding for the query text
            embedding = await self._get_embedding(query_text)
            
            # Search for similar vectors in Qdrant
            search_result = self.client.search(
                collection_name=self.collection_name,
                query_vector=embedding,
                limit=5,  # Retrieve top 5 most similar chunks
                with_payload=True
            )
            
            # Extract content from search results
            chunks = []
            for hit in search_result:
                chunk_data = {
                    "id": hit.id,
                    "content": hit.payload.get("content", ""),
                    "metadata": hit.payload.get("metadata", {}),
                    "score": hit.score
                }
                chunks.append(chunk_data)
                
            return chunks
        except Exception as e:
            print(f"Error retrieving chunks: {str(e)}")
            return []

    async def _get_embedding(self, text: str) -> List[float]:
        """
        Get embedding for the given text using OpenAI API
        """
        try:
            response = openai.Embedding.create(
                input=text,
                model="text-embedding-ada-002"  # Using OpenAI's embedding model
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error getting embedding: {str(e)}")
            # Return a dummy embedding in case of error
            return [0.0] * 1536  # Standard OpenAI embedding size