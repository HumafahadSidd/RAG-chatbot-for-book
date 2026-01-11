from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.models import PointStruct
import openai
import asyncio
import uuid
from langchain.text_splitter import RecursiveCharacterTextSplitter

from ..config.settings import settings
from ..models.document_chunk import DocumentChunk
from ..config.database import SessionLocal


class IngestionService:
    def __init__(self):
        # Initialize Qdrant client
        self.qdrant_client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY,
            prefer_grpc=True
        )
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        
        # Initialize OpenAI client
        openai.api_key = settings.OPENAI_API_KEY
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=64,
            length_function=len,
        )

    async def ingest_document(self, document_content: str, document_id: str = None, metadata: Dict[str, Any] = None) -> bool:
        """
        Ingest a document by splitting it into chunks, generating embeddings, and storing in Qdrant
        """
        if not document_id:
            document_id = str(uuid.uuid4())
        
        if not metadata:
            metadata = {}
        
        try:
            # Split document into chunks
            chunks = self.text_splitter.split_text(document_content)
            
            # Prepare points for Qdrant
            points = []
            for i, chunk in enumerate(chunks):
                # Generate embedding for the chunk
                embedding = await self._get_embedding(chunk)
                
                # Create payload
                payload = {
                    "document_id": document_id,
                    "content": chunk,
                    "metadata": metadata
                }
                
                # Create point
                point = PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding,
                    payload=payload
                )
                
                points.append(point)
            
            # Upload points to Qdrant
            self.qdrant_client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            # Also store metadata in Postgres
            db = SessionLocal()
            try:
                for chunk in chunks:
                    doc_chunk = DocumentChunk(
                        document_id=document_id,
                        content=chunk,
                        metadata=metadata
                    )
                    db.add(doc_chunk)
                db.commit()
            finally:
                db.close()
            
            return True
        except Exception as e:
            print(f"Error ingesting document: {str(e)}")
            return False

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

    async def create_collection(self):
        """
        Create the Qdrant collection if it doesn't exist
        """
        try:
            # Check if collection exists
            collections = self.qdrant_client.get_collections()
            collection_names = [collection.name for collection in collections.collections]
            
            if self.collection_name not in collection_names:
                # Create collection
                self.qdrant_client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE),
                )
                
                print(f"Created Qdrant collection: {self.collection_name}")
            else:
                print(f"Qdrant collection {self.collection_name} already exists")
                
            return True
        except Exception as e:
            print(f"Error creating collection: {str(e)}")
            return False